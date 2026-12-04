"""MuJoCo evaluator for the planar-pitch arm regimes R1 (easy) and R2 (medium).

What MuJoCo computes, what stays analytic
-----------------------------------------
MuJoCo : forward kinematics (mj_kinematics), Jacobian IK (mj_jacSite), collision with table / obstacle /
         non-adjacent links (mj_collision contacts), dynamic joint torque by inverse dynamics (mj_inverse)
         along a scripted minimum-jerk joint trajectory through the reached targets, 1 kg payload.
Analytic: tip sag (Euler-Bernoulli bending of hollow aluminium links + joint compliance, the validated model
         in robot_arm_bench.problems.ArmProblem.statics). A rigid-body simulator does not bend links.

Objectives (all minimised) F = [reach_miss, torque_Nm, sag_mm]
  reach_miss : share of the 30 targets with no collision-free IK solution (residual < REACH_TOL, joint limits)
  torque_Nm  : peak |joint torque| over the min-jerk tour home -> reached targets -> home (SEG_T s per segment);
               if no target is reached, the static torque of the fully stretched horizontal arm.
  sag_mm     : analytic, as in robot_arm_bench.problems
Invalid designs (see `evaluate_detail`) return the fixed penalty vector PENALTY with a reason string.
Deterministic: all IK starts come from a fixed bank, no clock or global RNG is used.
"""
from __future__ import annotations

import dataclasses
import time

import mujoco
import numpy as np

from ..problems import (E_AL, G, LOAD_MASS, MOTOR_MASS, REACH_TOL, RHO_AL, SHOULDER_H, WALL, ArmProblem,
                        easy as _easy, medium as _medium)

SEG_T = 1.0              # s per trajectory segment
N_SAMPLES = 8            # inverse-dynamics samples per segment
N_STARTS = 12            # fixed IK starts per target (plus warm start from the previous target)
IK_ITERS = 40
IK_DAMPING = 1e-3
TAU_LIMIT = 60.0         # N*m, actuator limit (above the 99th percentile of random easy designs; ~1% of random medium designs exceed it)
PENALTY = np.array([1.0, 400.0, 400.0])   # fixed penalty objectives for invalid designs (raw units)
TABLE_HALF_Y = 0.5
OBST_HALF_Y = 0.3
_BANK = np.random.default_rng(2024).random((N_STARTS, 8))   # unit-cube IK start bank (<= 8 joints)


def link_inertial(l, w, tail_masses, wall=WALL):
    """Mass, COM x-offset and diagonal inertia about the COM of a hollow square-section aluminium bar of length
    l (along +x) carrying point masses `tail_masses` = [(x_offset, mass), ...] (motor at x=0, payload at x=l)."""
    inner = max(w - 2 * wall, 0.0)
    m = RHO_AL * (w ** 2 - inner ** 2) * l
    ix = m * (w ** 2 + inner ** 2) / 6.0                         # about the bar axis
    iperp = m * (l ** 2 / 12.0 + (w ** 2 + inner ** 2) / 12.0)   # about a perpendicular axis through its COM
    items = [(l / 2.0, m)] + list(tail_masses)
    M = sum(mm for _, mm in items)
    com = sum(x * mm for x, mm in items) / M
    iy = iperp + m * (l / 2.0 - com) ** 2 + sum(mm * (x - com) ** 2 for x, mm in tail_masses)
    return M, com, np.array([ix, iy, iy])


def build_mjcf(l, w, base_x, obstacle=None, joint_lo=None, joint_hi=None, payload=LOAD_MASS):
    """MJCF string of a planar-pitch serial arm in the x-z plane (x forward, z up). Joint axis -y, so a positive
    angle rotates +x toward +z. Joint 0 sits at (base_x, SHOULDER_H); a motor mass (MOTOR_MASS) sits at every joint
    after the first, the payload at the tip. `payload` can be set to 0 for kinematic tests."""
    n = len(l)
    if joint_lo is None:
        joint_lo, joint_hi = ArmProblem._joint_limits(n)
    parts = ['<mujoco model="arm"><compiler angle="radian"/><option gravity="0 0 -9.81"/>',
             '<default><geom contype="1" conaffinity="1" rgba="0.55 0.6 0.7 1"/></default><worldbody>',
             f'<geom name="table" type="plane" size="2 {TABLE_HALF_Y} 0.1" rgba="0.85 0.85 0.8 1"/>']
    if obstacle is not None:
        o = obstacle
        parts.append(f'<geom name="obstacle" type="box" pos="{(o.xmin + o.xmax) / 2} 0 {(o.zmin + o.zmax) / 2}" '
                     f'size="{(o.xmax - o.xmin) / 2} {OBST_HALF_Y} {(o.zmax - o.zmin) / 2}" rgba="0.8 0.3 0.2 1"/>')
    parts.append(f'<body name="base" pos="{base_x} 0 {SHOULDER_H}">')
    closing = ""
    for j in range(n):
        tail = [(0.0, MOTOR_MASS)] if j > 0 else []
        if j == n - 1 and payload > 0:
            tail.append((l[j], payload))
        M, com, I = link_inertial(l[j], w[j], tail)
        pos = "0 0 0" if j == 0 else f"{l[j - 1]} 0 0"
        parts.append(f'<body name="link{j}" pos="{pos}"><joint name="j{j}" type="hinge" axis="0 -1 0" limited="true" '
                     f'range="{joint_lo[j]} {joint_hi[j]}"/>'
                     f'<inertial pos="{com} 0 0" mass="{M}" diaginertia="{I[0]} {I[1]} {I[2]}"/>'
                     f'<geom name="g{j}" type="box" pos="{l[j] / 2} 0 0" size="{l[j] / 2} {w[j] / 2} {w[j] / 2}" mass="0"/>')
        if j == n - 1:
            parts.append(f'<site name="tip" pos="{l[j]} 0 0" size="0.005"/>')
        closing += "</body>"
    parts.append(closing + "</body></worldbody></mujoco>")
    return "".join(parts)


class MJArmEvaluator:
    """Evaluates one decoded design (lengths, widths, base_x) with MuJoCo."""

    def __init__(self, problem: ArmProblem):
        self.p = problem

    # ---- model
    def model(self, l, w, base_x):
        m = mujoco.MjModel.from_xml_string(build_mjcf(l, w, base_x, self.p.obstacle))
        return m, mujoco.MjData(m)

    @staticmethod
    def contacts(m, d):
        mujoco.mj_kinematics(m, d)
        mujoco.mj_collision(m, d)
        return d.ncon

    def tip(self, m, d, q):
        d.qpos[:] = q
        mujoco.mj_kinematics(m, d)
        return d.site_xpos[m.site("tip").id][[0, 2]].copy()

    # ---- IK (Jacobian DLS, MuJoCo kinematics + mj_jacSite), collision-free solution search
    def ik(self, m, d, target, q_warm):
        lo, hi = m.jnt_range[:, 0], m.jnt_range[:, 1]
        n = m.nq
        sid = m.site("tip").id
        jacp = np.zeros((3, m.nv))
        starts = [q_warm] + [lo + _BANK[k, :n] * (hi - lo) for k in range(N_STARTS)]
        best_res = np.inf
        for q0 in starts:
            q = np.clip(q0, lo, hi).copy()
            for _ in range(IK_ITERS):
                d.qpos[:] = q
                mujoco.mj_kinematics(m, d)
                mujoco.mj_comPos(m, d)                      # required before mj_jacSite (cdof)
                mujoco.mj_jacSite(m, d, jacp, None, sid)
                err = target - d.site_xpos[sid][[0, 2]]
                res = float(np.hypot(*err))
                if res < REACH_TOL * 0.5:
                    break
                J = jacp[[0, 2], :]
                dq = J.T @ np.linalg.solve(J @ J.T + IK_DAMPING * np.eye(2), err)
                q = np.clip(q + dq, lo, hi)
            d.qpos[:] = q
            mujoco.mj_kinematics(m, d)
            res = float(np.linalg.norm(target - d.site_xpos[sid][[0, 2]]))
            best_res = min(best_res, res)
            if res < REACH_TOL and self.contacts(m, d) == 0:
                return q, res
        return None, best_res

    # ---- trajectory torque
    def tour_torque(self, m, d, Q):
        """Peak |joint torque| over a min-jerk tour home -> Q[0] -> ... -> home (inverse dynamics).
        Constraints (contacts, joint limits) are disabled here: the torque is the rigid-body actuation demand,
        not the reaction of a table or a joint stop that the scripted path might graze."""
        flags = m.opt.disableflags
        m.opt.disableflags = flags | int(mujoco.mjtDisableBit.mjDSBL_CONSTRAINT)
        try:
            return self._tour_torque(m, d, Q)
        finally:
            m.opt.disableflags = flags

    def _tour_torque(self, m, d, Q):
        n = m.nq
        q_home = np.zeros(n)
        q_home[0] = np.pi / 2
        order, cur, rest = [], q_home, list(range(len(Q)))
        while rest:                                              # greedy nearest-neighbour tour in joint space
            k = min(rest, key=lambda i: float(np.linalg.norm(Q[i] - cur)))
            order.append(k); rest.remove(k); cur = Q[k]
        wps = [q_home] + [Q[k] for k in order] + [q_home]
        tau = np.linspace(0.0, 1.0, N_SAMPLES + 1)
        s = 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5
        sd = (30 * tau ** 2 - 60 * tau ** 3 + 30 * tau ** 4) / SEG_T
        sdd = (60 * tau - 180 * tau ** 2 + 120 * tau ** 3) / SEG_T ** 2
        peak = 0.0
        for a, b in zip(wps[:-1], wps[1:]):
            dq = b - a
            for i in range(len(tau)):
                d.qpos[:] = a + dq * s[i]
                d.qvel[:] = dq * sd[i]
                d.qacc[:] = dq * sdd[i]
                mujoco.mj_inverse(m, d)
                peak = max(peak, float(np.abs(d.qfrc_inverse).max()))
        return peak

    def static_stretched_torque(self, m, d):
        flags = m.opt.disableflags
        m.opt.disableflags = flags | int(mujoco.mjtDisableBit.mjDSBL_CONSTRAINT)
        d.qpos[:] = 0.0; d.qvel[:] = 0.0; d.qacc[:] = 0.0
        mujoco.mj_inverse(m, d)
        m.opt.disableflags = flags
        return float(np.abs(d.qfrc_inverse[0]))

    # ---- full evaluation
    def evaluate_detail(self, x):
        p = self.p
        dec = p.decode(x)
        l, w, base_x = dec["lengths"], dec["widths"], dec["base_x"]
        try:
            m, d = self.model(l, w, base_x)
        except Exception as e:                                         # unstable / uncompilable model
            return dict(F=PENALTY.copy(), valid=False, reason=f"compile_error:{type(e).__name__}")
        q_home = np.zeros(m.nq); q_home[0] = np.pi / 2
        d.qpos[:] = q_home
        if self.contacts(m, d) > 0:
            return dict(F=PENALTY.copy(), valid=False, reason="rest_collision")
        sols, warm = [], q_home
        for tgt in p.targets:
            q, _ = self.ik(m, d, tgt, warm)
            if q is not None:
                sols.append(q); warm = q
        miss = 1.0 - len(sols) / len(p.targets)
        tau = self.tour_torque(m, d, np.array(sols)) if sols else self.static_stretched_torque(m, d)
        if not np.isfinite(tau):
            return dict(F=PENALTY.copy(), valid=False, reason="non_finite_dynamics")
        if tau > TAU_LIMIT:
            return dict(F=PENALTY.copy(), valid=False, reason="torque_limit", torque=tau)
        _, sag = p.statics(l, w)
        return dict(F=np.array([miss, tau, sag]), valid=True, reason="", n_reached=len(sols))


class MJArmProblem(ArmProblem):
    """ArmProblem whose evaluator is MuJoCo. Same variables, canonicalisation, normalisation interface."""

    def __post_init__(self):
        super().__post_init__()
        self._ev = MJArmEvaluator(self)
        self.n_invalid = 0
        self.invalid_reasons: dict = {}

    def evaluate_one(self, x):
        out = self._ev.evaluate_detail(x)
        if not out["valid"]:
            self.n_invalid += 1
            self.invalid_reasons[out["reason"]] = self.invalid_reasons.get(out["reason"], 0) + 1
        return out["F"]


def _wrap(base: ArmProblem, suffix="_mj") -> MJArmProblem:
    kw = {f.name: getattr(base, f.name) for f in dataclasses.fields(base) if f.init}
    kw["name"] = base.name + suffix
    return MJArmProblem(**kw)


def easy_mj() -> MJArmProblem:
    """MuJoCo R1. Bounds unchanged after the 2026-11-20 check: base_x upper 0.20 is a physical limit (the shoulder cannot sit inside the target workspace, which starts at x=0.15; widening to 0.30 just moved the Pareto edge there: 64% at the new bound)."""
    p = _wrap(_easy())
    return p


def medium_mj() -> MJArmProblem:
    """MuJoCo R2. Bounds widened 2026-11-20: link length min 0.08 -> 0.05 m, tube width min 0.02 -> 0.012 m (wall 1.5 mm),
    (Pareto designs sat at these bounds); base_x unchanged at 0.20 (same physical limit as R1)."""
    p = _wrap(_medium()); L = p.max_links
    p.xl = p.xl.copy(); p.xu = p.xu.copy()
    p.xl[1:1 + L] = 0.05; p.xl[1 + L:1 + 2 * L] = 0.012; 
    return p


MJ_PROBLEMS = {"easy_mj": easy_mj, "medium_mj": medium_mj}
