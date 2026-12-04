"""R4 'hard, noisy' regime: parallel-jaw gripper design scored by grasp failure rate in MuJoCo contact simulation.

Design x = [finger_len (m), finger_width (m), pad_friction, opening (m), grip_force (N)]  (5 variables)
Objectives (minimised): [fail_rate, gripper_mass_g, footprint_mm]
  fail_rate    : share of k trials in which the object is not held after approach-close-lift-shake-hold. NOISY:
                 every trial draws an object (6 primitives: 2 boxes, 2 cylinders, 2 spheres), object pose
                 (+-1.5 cm, yaw), and a pad-friction contamination factor in [0.7, 1] from rng(seed, trial).
  mass_g       : analytic gripper mass (palm + fingers + actuator mass growing with grip force)
  footprint_mm : jaw span (opening + 2 finger thicknesses), the width the gripper occupies
Deterministic given (design, seed); `evaluate_one` uses seed = counter so repeated calls give independent noise
(the whole sequence is reproducible given the order of calls). Scripted controller: approach, descend, close
(force control), lift, shake (5 Hz, 2 cm, z and y), hold. Palm is a mocap body welded to a free palm.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field

import mujoco
import numpy as np

from ..problems import ArmProblem

DT = 0.002
FINGER_T = 0.008           # finger thickness (m)
PALM_M = 0.15              # kg
FINGER_RHO = 1200.0        # kg/m^3 (printed polymer)
ACT_KG_PER_N = 0.006       # actuator mass per newton of grip force
OBJECTS = [   # (type, size, ) sizes are MuJoCo half-sizes ; density 600 kg/m^3
    ("box", (0.020, 0.020, 0.030)), ("box", (0.035, 0.035, 0.025)),
    ("cylinder", (0.020, 0.040)), ("cylinder", (0.035, 0.025)),
    ("sphere", (0.025,)), ("sphere", (0.040,)),
]
OBJ_RHO = 600.0
T_APPROACH, T_DESCEND, T_CLOSE, T_SETTLE, T_LIFT, T_SHAKE, T_HOLD = 0.4, 0.5, 0.5, 0.2, 0.5, 0.8, 0.4
LIFT_H, SHAKE_A, SHAKE_F = 0.15, 0.02, 5.0
SUCCESS_Z = 0.07


def _obj_height(o):
    t, s = o
    return 2 * s[2] if t == "box" else (2 * s[1] if t == "cylinder" else 2 * s[0])


def gripper_mass_g(x):
    L, W, mu, opening, F = x
    fingers = 2 * FINGER_RHO * FINGER_T * W * L
    return 1000.0 * (PALM_M + fingers + ACT_KG_PER_N * F)


def build_mjcf_grasp(x, obj, obj_pos, obj_yaw, pad_mu, palm_z, dt=DT):
    L, W, mu, opening, F = x
    otype, size = obj
    gap = opening / 2.0 + FINGER_T / 2.0
    sz = " ".join(str(v) for v in size)
    oh = _obj_height(obj)
    if otype == "box":
        vol = 8 * size[0] * size[1] * size[2]
    elif otype == "cylinder":
        vol = np.pi * size[0] ** 2 * 2 * size[1]
    else:
        vol = 4 / 3 * np.pi * size[0] ** 3
    omass = OBJ_RHO * vol
    return f"""<mujoco model="grasp"><compiler angle="radian"/><option gravity="0 0 -9.81" timestep="{dt}" cone="elliptic" impratio="10"/>
<default><geom friction="0.6 0.005 0.0001" condim="3"/></default>
<worldbody>
<geom name="table" type="plane" size="1 1 0.1" friction="0.8 0.005 0.0001"/>
<body name="mocap" mocap="true" pos="0 0 {palm_z}"/>
<body name="palm" pos="0 0 {palm_z}"><freejoint name="palmfree"/>
 <inertial pos="0 0 0" mass="{PALM_M}" diaginertia="1e-3 1e-3 1e-3"/>
 <geom name="palmg" type="box" size="0.04 {gap + FINGER_T} 0.01" contype="0" conaffinity="0" mass="0"/>
 <body name="f1" pos="0 {gap} {-L / 2}"><joint name="s1" type="slide" axis="0 1 0" range="{-opening / 2 - FINGER_T} 0" damping="20"/>
  <inertial pos="0 0 0" mass="{FINGER_RHO * FINGER_T * W * L}" diaginertia="1e-5 1e-5 1e-5"/>
  <geom name="pad1" type="box" size="{W / 2} {FINGER_T / 2} {L / 2}" friction="{pad_mu} 0.005 0.0001" priority="1" mass="0"/></body>
 <body name="f2" pos="0 {-gap} {-L / 2}"><joint name="s2" type="slide" axis="0 1 0" range="0 {opening / 2 + FINGER_T}" damping="20"/>
  <inertial pos="0 0 0" mass="{FINGER_RHO * FINGER_T * W * L}" diaginertia="1e-5 1e-5 1e-5"/>
  <geom name="pad2" type="box" size="{W / 2} {FINGER_T / 2} {L / 2}" friction="{pad_mu} 0.005 0.0001" priority="1" mass="0"/></body>
</body>
<body name="obj" pos="{obj_pos[0]} {obj_pos[1]} {oh / 2 + 1e-3}" euler="0 0 {obj_yaw}"><freejoint name="objfree"/>
 <geom name="objg" type="{otype}" size="{sz}" mass="{omass}"/></body>
</worldbody>
<equality><weld body1="mocap" body2="palm" solref="0.01 1"/></equality>
<actuator><motor name="a1" joint="s1" gear="1" ctrlrange="-100 0"/><motor name="a2" joint="s2" gear="1" ctrlrange="0 100"/></actuator>
</mujoco>"""


def _minjerk(tau):
    tau = np.clip(tau, 0.0, 1.0)
    return 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5


def run_trial(x, rng, record=None, dt=DT, objects=None):
    """One grasp trial. Returns (success, info). `record`: optional list that receives (t, qpos copy) every 20 steps."""
    L, W, mu, opening, F = x
    objs = OBJECTS if objects is None else objects
    obj = objs[int(rng.integers(len(objs)))]
    oh = _obj_height(obj)
    obj_pos = rng.uniform(-0.015, 0.015, 2)
    yaw = rng.uniform(-np.pi / 4, np.pi / 4)
    pad_mu = float(mu * rng.uniform(0.7, 1.0))
    palm_z_grasp = L + 0.004                           # fingertips 4 mm above the table
    xml = build_mjcf_grasp(x, obj, obj_pos, yaw, pad_mu, palm_z_grasp + 0.2, dt=dt)
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    z_hi = palm_z_grasp + 0.2
    t_all = [T_APPROACH, T_DESCEND, T_CLOSE, T_SETTLE, T_LIFT, T_SHAKE, T_HOLD]
    t_end = np.cumsum(t_all)
    n_steps = int(t_end[-1] / dt)
    oid = m.body("obj").id
    for k in range(n_steps):
        t = k * dt
        pos = np.array([0.0, 0.0, z_hi])
        if t < t_end[1]:                                # approach is a hover above the object; then descend
            if t >= t_end[0]:
                pos[2] = z_hi + (palm_z_grasp - z_hi) * _minjerk((t - t_end[0]) / T_DESCEND)
        else:
            pos[2] = palm_z_grasp
        if t >= t_end[3]:                               # lift
            pos[2] = palm_z_grasp + LIFT_H * _minjerk((t - t_end[3]) / T_LIFT)
        if t >= t_end[4]:                               # shake
            ts = t - t_end[4]
            pos[2] += SHAKE_A * np.sin(2 * np.pi * SHAKE_F * ts)
            pos[1] += SHAKE_A * np.sin(2 * np.pi * SHAKE_F * ts + 1.0)
        d.mocap_pos[0] = pos
        if t >= t_end[1]:                               # close: ramp grip force
            ramp = min(1.0, (t - t_end[1]) / (0.5 * T_CLOSE))
            d.ctrl[0], d.ctrl[1] = -F * ramp, F * ramp
        mujoco.mj_step(m, d)
        if record is not None and k % 20 == 0:
            record.append((t, d.qpos.copy(), d.mocap_pos[0].copy()))
    z_obj = d.xpos[oid][2]
    palm = d.xpos[m.body("palm").id]
    held = (z_obj > SUCCESS_Z) and (np.linalg.norm(d.xpos[oid] - palm) < L + 0.06)
    return bool(held), dict(obj=OBJECTS.index(obj), z=float(z_obj))


def evaluate_grasp(x, seed, k=8, record=None, dt=DT, objects=None):
    """fail_rate over k trials with rng streams (seed, trial). Returns F and per-trial outcomes."""
    ok = []
    for i in range(k):
        s, info = run_trial(x, np.random.default_rng([int(seed), i]), record=record if i == 0 else None, dt=dt, objects=objects)
        ok.append(s)
    return 1.0 - float(np.mean(ok)), ok


@dataclass
class GraspProblem(ArmProblem):
    k_trials: int = 8
    dt: float = DT
    objects: tuple = None          # per-instance object set (None = all 6 primitives)
    counter: int = field(default=0, init=False)
    noise_seed0: int = 0
    n_invalid: int = 0
    invalid_reasons: dict = field(default_factory=dict)
    noisy: bool = True

    def __post_init__(self):
        self.targets = None
        self._cfg_unit = None

    def decode(self, x):
        return dict(x=np.asarray(x, float))

    def canonical(self, x):
        return np.asarray(x, float).copy()

    def evaluate_one(self, x, seed=None):
        if seed is None:
            seed = self.noise_seed0 * 1_000_003 + self.counter
            self.counter += 1
        x = np.asarray(x, float)
        fail, _ = evaluate_grasp(x, seed, self.k_trials, dt=self.dt, objects=self.objects)
        return np.array([fail, gripper_mass_g(x), 1000.0 * (x[3] + 2 * FINGER_T)])

    def evaluate(self, X):
        return np.array([self.evaluate_one(x) for x in np.atleast_2d(X)])

    def calibrate_bounds(self, n=300, seed=999):
        rng = np.random.default_rng(seed)
        F = np.array([self.evaluate_one(x, seed=10_000 + i) for i, x in enumerate(self.sample(n, rng))])
        self.f_ideal = np.array([0.0, F[:, 1].min() * 0.9, F[:, 2].min() * 0.9])
        self.f_nadir = np.array([1.0, np.quantile(F[:, 1], 0.9), np.quantile(F[:, 2], 0.9)])
        return self.f_ideal, self.f_nadir


def gripper() -> GraspProblem:
    return GraspProblem(
        name="gripper", n_var=5,
        xl=np.array([0.03, 0.01, 0.2, 0.05, 2.0]), xu=np.array([0.12, 0.04, 1.5, 0.14, 40.0]),
        var_names=["finger_len", "finger_width", "pad_friction", "opening", "grip_force"],
        max_links=1, variable_links=False,
        obj_names=("fail_rate", "mass_g", "footprint_mm"))


def gripper_slow() -> GraspProblem:
    """Genuinely slow measured evaluator (2026-11-20): R4 with k=32 grasp trials and a 2x finer timestep (1 ms),
    ~1 s per evaluation; used to validate the wall-clock cost projection with real parallel runs."""
    p = gripper(); p.name = "gripper_slow"; p.k_trials = 32; p.dt = 0.001
    return p
