"""R3 'spatial' regime: base yaw + 2-4 pitch links + a wrist pitch link, 3-D targets, three obstacles, 22 variables.

x = [n_links, l1..l4, w1..w4, t1..t4, l_wrist, s_yaw, s_1..s_4, s_wrist, base_x, base_y]
  n_links in [1.5, 4.5) rounded to 2..4 pitch links (the wrist is always present); l, w: link length / outer width;
  t: wall thickness (mm-scale, hollow aluminium section); s_k: actuator size factor of joint k (yaw, pitch 1-4, wrist),
  scales the motor mass (MOTOR_MASS * s) and the rated torque (RATED_TORQUE * s).
Same split as R1/R2: MuJoCo = kinematics (mj_kinematics/mj_jacSite IK), collision (mj_collision), dynamic torque
(mj_inverse along a min-jerk tour); analytic = Euler-Bernoulli sag + joint compliance (vertical plane, arm stretched).
Objectives: reach_miss, torque_Nm (peak |tau| over joints and tour), sag_mm. Invalid (fixed PENALTY, reason string):
compile_error, rest_collision, actuator_limit (|tau_k| > RATED_TORQUE * s_k), non_finite_dynamics.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import mujoco
import numpy as np

from ..problems import E_AL, G, LOAD_MASS, MOTOR_MASS, REACH_TOL, RHO_AL, SHOULDER_H, ArmProblem, Obstacle
from .arm import IK_DAMPING, IK_ITERS, N_SAMPLES, N_STARTS, SEG_T, _BANK, link_inertial

RATED_TORQUE = 70.0   # was 45, then 60 (2026-11-20: realistic mid-size joint actuator, bounds check)
PENALTY3 = np.array([1.0, 400.0, 400.0])
PEDESTAL_H = 0.10
L_MAX = 4
OBSTACLES = [  # (xmin, xmax, ymin, ymax, zmin, zmax)
    (0.45, 0.55, -0.35, 0.00, 0.00, 0.35),    # shelf lip
    (0.30, 0.70, 0.15, 0.45, 0.35, 0.45),     # overhang
    (0.70, 0.80, -0.40, -0.30, 0.00, 0.60),   # pillar
]
JOINT_LO = np.deg2rad(np.array([-170., -10, -150, -150, -150, -150]))
JOINT_HI = np.deg2rad(np.array([170., 190, 150, 150, 150, 150]))


def _targets3(seed=0, n=30):
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < n:
        p = np.array([rng.uniform(0.15, 1.0), rng.uniform(-0.5, 0.5), rng.uniform(0.05, 0.7)])
        if not any(o[0] - .02 < p[0] < o[1] + .02 and o[2] - .02 < p[1] < o[3] + .02 and o[4] - .02 < p[2] < o[5] + .02
                   for o in OBSTACLES):
            out.append(p)
    return np.array(out)


def build_mjcf3(n, l, w, t, lw, s, base_xy, wrist_w=0.03, wrist_t=0.0015):
    """Joints: yaw (z), pitch 1..n, wrist pitch. Pitch axes are -y of the yawed frame (positive = up)."""
    parts = ['<mujoco model="arm3d"><compiler angle="radian"/><option gravity="0 0 -9.81"/>',
             '<default><geom contype="1" conaffinity="1" rgba="0.55 0.6 0.7 1"/></default><worldbody>',
             '<geom name="table" type="plane" size="2 2 0.1" rgba="0.85 0.85 0.8 1"/>']
    for k, o in enumerate(OBSTACLES):
        parts.append(f'<geom name="obs{k}" type="box" pos="{(o[0] + o[1]) / 2} {(o[2] + o[3]) / 2} {(o[4] + o[5]) / 2}" '
                     f'size="{(o[1] - o[0]) / 2} {(o[3] - o[2]) / 2} {(o[5] - o[4]) / 2}" rgba="0.8 0.3 0.2 1"/>')
    parts.append(f'<body name="base" pos="{base_xy[0]} {base_xy[1]} {PEDESTAL_H}">')
    parts.append(f'<geom name="pedestal" type="cylinder" pos="0 0 {-PEDESTAL_H / 2}" size="0.05 {PEDESTAL_H / 2}" '
                 f'contype="0" conaffinity="0"/>')
    # yaw joint carries a zero-length body (its motor sits at the base)
    parts.append(f'<body name="yaw" pos="0 0 0"><joint name="j0" type="hinge" axis="0 0 1" limited="true" '
                 f'range="{JOINT_LO[0]} {JOINT_HI[0]}"/><inertial pos="0 0 0" mass="{MOTOR_MASS * s[0]}" '
                 f'diaginertia="1e-4 1e-4 1e-4"/>')
    lens = list(l[:n]) + [lw]
    wid = list(w[:n]) + [wrist_w]
    thk = list(t[:n]) + [wrist_t]
    closing = "</body>"
    nl = n + 1
    for j in range(nl):
        tail = []
        if j > 0:
            tail.append((0.0, MOTOR_MASS * s[1 + j]))        # motor of joint j (pitch joints 2.. and wrist)
        if j == nl - 1:
            tail.append((lens[j], LOAD_MASS))
        M, com, I = link_inertial(lens[j], wid[j], tail, wall=thk[j])
        if j == 0:                                            # shoulder motor sits on the yaw axis: add as point mass at 0
            M0, com0, I0 = link_inertial(lens[j], wid[j], tail + [(0.0, MOTOR_MASS * s[1])], wall=thk[j])
            M, com, I = M0, com0, I0
        pos = "0 0 0" if j == 0 else f"{lens[j - 1]} 0 0"
        parts.append(f'<body name="link{j}" pos="{pos}"><joint name="j{j + 1}" type="hinge" axis="0 -1 0" '
                     f'limited="true" range="{JOINT_LO[1 + (j if j < n else 4)]} {JOINT_HI[1 + (j if j < n else 4)]}"/>'
                     f'<inertial pos="{com} 0 0" mass="{M}" diaginertia="{I[0]} {I[1]} {I[2]}"/>'
                     f'<geom name="g{j}" type="box" pos="{lens[j] / 2} 0 0" size="{lens[j] / 2} {wid[j] / 2} {wid[j] / 2}" mass="0"/>')
        if j == nl - 1:
            parts.append(f'<site name="tip" pos="{lens[j]} 0 0" size="0.005"/>')
        closing += "</body>"
    parts.append(closing + "</body></worldbody></mujoco>")
    return "".join(parts)


@dataclass
class SpatialProblem(ArmProblem):
    """22-variable spatial problem. Reuses ArmProblem for normalisation / sampling / canonicalisation interface."""
    targets3: np.ndarray = field(init=False, default=None)

    def __post_init__(self):
        self.targets = _targets3(self.target_seed)            # (30, 3)
        self._cfg_unit = None
        self.n_invalid = 0
        self.invalid_reasons = {}

    # ---- variable layout
    def decode(self, x):
        x = np.asarray(x, float)
        n = int(np.clip(np.round(x[0]), 2, L_MAX))
        return dict(n_links=n, lengths=x[1:1 + n].copy(), widths=x[5:5 + n].copy(), walls=x[9:9 + n].copy(),
                    wrist=float(x[13]), s=np.concatenate([[x[14]], x[15:15 + n], [x[19]]]).copy(),
                    base=np.array(x[20:22]))

    def inactive_cols(self, n):
        cols = []
        for j in range(n, L_MAX):
            cols += [1 + j, 5 + j, 9 + j, 15 + j]
        return cols

    def canonical(self, x):
        x = np.asarray(x, float).copy()
        n = int(np.clip(np.round(x[0]), 2, L_MAX)); x[0] = n
        for c in self.inactive_cols(n):
            x[c] = self.xl[c]
        return x

    # ---- statics (analytic sag in the vertical plane, arm stretched)
    def statics3(self, d):
        n = d["n_links"]
        l = np.concatenate([d["lengths"], [d["wrist"]]]); w = np.concatenate([d["widths"], [0.03]])
        t = np.concatenate([d["walls"], [0.0015]]); s = d["s"]
        inner = np.maximum(w - 2 * t, 0.0)
        area, I = w ** 2 - inner ** 2, (w ** 4 - inner ** 4) / 12.0
        m_link = RHO_AL * area * l
        js = np.concatenate([[0.0], np.cumsum(l)]); L = js[-1]
        loads = [(L, LOAD_MASS * G)]
        for j in range(1, len(l)):
            loads.append((js[j], MOTOR_MASS * s[1 + j] * G))
        loads.append((0.0, MOTOR_MASS * s[1] * G))
        torque_static = sum(sp * f for sp, f in loads) + float(np.sum(m_link * G * (js[:-1] + l / 2)))
        defl, segs = 0.0, 25
        for i in range(len(l)):
            sv = js[i] + (np.arange(segs) + 0.5) / segs * l[i]; ds = l[i] / segs
            M = np.zeros_like(sv)
            for sp, f in loads:
                M += f * np.clip(sp - sv, 0, None)
            for k in range(len(l)):
                a, b = js[k], js[k + 1]; q = m_link[k] * G / l[k]; lo = np.clip(sv, a, b)
                M += q * ((b - sv) ** 2 - np.clip(lo - sv, 0, None) ** 2) / 2 * (b > sv)
            defl += np.sum(M / (E_AL * I[i]) * (L - sv) * ds)
        for j in range(len(l)):
            sj = js[j]
            Mj = sum(f * max(sp - sj, 0.0) for sp, f in loads)
            Mj += float(np.sum(m_link * G * np.clip(js[:-1] + l / 2 - sj, 0, None)))
            defl += Mj / 5.0e3 * (L - sj)
        return float(torque_static), float(defl * 1e3)

    def evaluate_one(self, x):
        out = SpatialEvaluator(self).evaluate_detail(x)
        if not out["valid"]:
            self.n_invalid += 1
            self.invalid_reasons[out["reason"]] = self.invalid_reasons.get(out["reason"], 0) + 1
        return out["F"]

    def evaluate(self, X):
        return np.array([self.evaluate_one(x) for x in np.atleast_2d(X)])


class SpatialEvaluator:
    def __init__(self, problem):
        self.p = problem

    def model(self, d):
        xml = build_mjcf3(d["n_links"], d["lengths"], d["widths"], d["walls"], d["wrist"], d["s"], d["base"])
        m = mujoco.MjModel.from_xml_string(xml)
        return m, mujoco.MjData(m)

    @staticmethod
    def contacts(m, dd):
        mujoco.mj_kinematics(m, dd); mujoco.mj_collision(m, dd)
        return dd.ncon

    def q_home(self, m):
        q = np.zeros(m.nq); q[1] = np.pi / 2
        return q

    def ik(self, m, dd, target, q_warm):
        lo, hi = m.jnt_range[:, 0], m.jnt_range[:, 1]
        sid = m.site("tip").id
        jacp = np.zeros((3, m.nv))
        starts = [q_warm] + [lo + _BANK[k, :m.nq] * (hi - lo) for k in range(N_STARTS)]
        for q0 in starts:
            q = np.clip(q0, lo, hi).copy()
            for _ in range(IK_ITERS):
                dd.qpos[:] = q
                mujoco.mj_kinematics(m, dd); mujoco.mj_comPos(m, dd)
                mujoco.mj_jacSite(m, dd, jacp, None, sid)
                err = target - dd.site_xpos[sid]
                if np.linalg.norm(err) < REACH_TOL * 0.5:
                    break
                q = np.clip(q + jacp.T @ np.linalg.solve(jacp @ jacp.T + IK_DAMPING * np.eye(3), err), lo, hi)
            dd.qpos[:] = q
            mujoco.mj_kinematics(m, dd)
            if np.linalg.norm(target - dd.site_xpos[sid]) < REACH_TOL and self.contacts(m, dd) == 0:
                return q
        return None

    def tour(self, m, dd, Q):
        """peak |tau_k| per joint over the tour (constraints disabled for inverse dynamics)."""
        flags = m.opt.disableflags
        m.opt.disableflags = flags | int(mujoco.mjtDisableBit.mjDSBL_CONSTRAINT)
        try:
            q_home = self.q_home(m)
            order, cur, rest = [], q_home, list(range(len(Q)))
            while rest:
                k = min(rest, key=lambda i: float(np.linalg.norm(Q[i] - cur)))
                order.append(k); rest.remove(k); cur = Q[k]
            wps = [q_home] + [Q[k] for k in order] + [q_home]
            tau = np.linspace(0.0, 1.0, N_SAMPLES + 1)
            s = 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5
            sd = (30 * tau ** 2 - 60 * tau ** 3 + 30 * tau ** 4) / SEG_T
            sdd = (60 * tau - 180 * tau ** 2 + 120 * tau ** 3) / SEG_T ** 2
            peak = np.zeros(m.nv)
            for a, b in zip(wps[:-1], wps[1:]):
                dq = b - a
                for i in range(len(tau)):
                    dd.qpos[:] = a + dq * s[i]; dd.qvel[:] = dq * sd[i]; dd.qacc[:] = dq * sdd[i]
                    mujoco.mj_inverse(m, dd)
                    peak = np.maximum(peak, np.abs(dd.qfrc_inverse))
            return peak
        finally:
            m.opt.disableflags = flags

    def static_peak(self, m, dd):
        flags = m.opt.disableflags
        m.opt.disableflags = flags | int(mujoco.mjtDisableBit.mjDSBL_CONSTRAINT)
        dd.qpos[:] = 0.0; dd.qvel[:] = 0.0; dd.qacc[:] = 0.0
        mujoco.mj_inverse(m, dd)
        m.opt.disableflags = flags
        return np.abs(dd.qfrc_inverse).copy()

    def evaluate_detail(self, x):
        p = self.p
        d = p.decode(x)
        try:
            m, dd = self.model(d)
        except Exception as e:
            return dict(F=PENALTY3.copy(), valid=False, reason=f"compile_error:{type(e).__name__}")
        dd.qpos[:] = self.q_home(m)
        if self.contacts(m, dd) > 0:
            return dict(F=PENALTY3.copy(), valid=False, reason="rest_collision")
        sols, warm = [], self.q_home(m)
        for tgt in p.targets:
            q = self.ik(m, dd, tgt, warm)
            if q is not None:
                sols.append(q); warm = q
        miss = 1.0 - len(sols) / len(p.targets)
        peak = self.tour(m, dd, np.array(sols)) if sols else self.static_peak(m, dd)
        if not np.isfinite(peak).all():
            return dict(F=PENALTY3.copy(), valid=False, reason="non_finite_dynamics")
        s = d["s"]                                  # joint order: yaw, pitch 1..n, wrist -> matches nv ordering
        if np.any(peak > RATED_TORQUE * s):
            return dict(F=PENALTY3.copy(), valid=False, reason="actuator_limit")
        _, sag = p.statics3(d)
        return dict(F=np.array([miss, float(peak.max()), sag]), valid=True, reason="", n_reached=len(sols))


def spatial() -> SpatialProblem:
    xl = np.concatenate([[1.5], np.full(4, 0.10), np.full(4, 0.03), np.full(4, 0.001), [0.05],
                         [0.6], np.full(4, 0.6), [0.6], [-0.2, -0.2]])
    xl[3:5] = 0.05                      # l3, l4 min (was 0.10)
    xl[7:9] = 0.02                      # w3, w4 min (was 0.03)
    xl[11:13] = 0.0008                  # t3, t4 wall min (was 0.001)
    xl[17:19] = 0.4                     # s3, s4 actuator scale min (was 0.6)
    xl[19] = 0.4                        # s_wrist min
    xu = np.concatenate([[4.499], np.full(4, 0.40), np.full(4, 0.08), np.full(4, 0.003), [0.35],
                         [2.0], np.full(4, 2.0), [2.0], [0.2, 0.2]])
    names = (["n_links"] + [f"l{i+1}" for i in range(4)] + [f"w{i+1}" for i in range(4)] +
             [f"t{i+1}" for i in range(4)] + ["l_wrist", "s_yaw"] + [f"s{i+1}" for i in range(4)] +
             ["s_wrist", "base_x", "base_y"])
    return SpatialProblem(name="spatial", n_var=22, xl=xl, xu=xu, var_names=names, max_links=4, variable_links=True)
