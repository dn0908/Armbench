"""Planar robot-arm design problems with cheap analytic physics.

Each design is scored on three objectives, all minimised:
  0. reach_miss : share of the target points the arm cannot reach
  1. torque     : worst-case static shoulder torque (N*m), arm horizontal, 1 kg load
  2. sag        : worst-case tip deflection (mm), arm horizontal, 1 kg load

The arm moves in a vertical plane (x forward, z up). The shoulder sits at
(base_x, SHOULDER_H) above a table at z = 0. Reachability is computed with a
fixed bank of joint configurations (identical for every design, so the
evaluator is deterministic) followed by vectorised damped-least-squares IK.

Regimes
-------
easy   : 3 links. x = [l1, l2, l3, width, base_x]                    (5 vars)
medium : 2-5 links, per-link length and width, plus an obstacle.
         x = [n_links, l1..l5, w1..w5, base_x]                      (12 vars)
         n_links is continuous in [1.5, 5.5) and rounded; lengths and
         widths of unused links are inactive (ignored).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

G = 9.81
RHO_AL = 2700.0          # kg/m^3
E_AL = 69e9              # Pa
WALL = 0.0015            # m, wall thickness of square hollow links
MOTOR_MASS = 0.35        # kg, actuator at every joint after the shoulder
JOINT_K = 5.0e3          # N*m/rad, torsional stiffness of each joint
LOAD_MASS = 1.0          # kg at the tip
SHOULDER_H = 0.10        # m above the table
REACH_TOL = 0.01         # m, IK residual that counts as reached
N_TARGETS = 30


def _targets(seed: int = 0, n: int = N_TARGETS) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = rng.uniform(0.15, 1.00, n)
    z = rng.uniform(0.02, 0.70, n)
    return np.stack([x, z], 1)


@dataclass
class Obstacle:
    """Axis-aligned box in the x-z plane that no link may pass through."""
    xmin: float
    xmax: float
    zmin: float
    zmax: float


@dataclass
class ArmProblem:
    name: str
    n_var: int
    xl: np.ndarray
    xu: np.ndarray
    var_names: list
    max_links: int
    variable_links: bool
    obstacle: Obstacle | None = None
    n_obj: int = 3
    obj_names: tuple = ("reach_miss", "torque_Nm", "sag_mm")
    n_cfg: int = 20000
    target_seed: int = 0
    # fixed normalisation bounds for hypervolume, filled by calibrate_bounds()
    f_ideal: np.ndarray | None = None
    f_nadir: np.ndarray | None = None
    targets: np.ndarray = field(init=False)
    _cfg_unit: np.ndarray = field(init=False, repr=False)

    def __post_init__(self):
        self.targets = _targets(self.target_seed)
        rng = np.random.default_rng(12345)
        self._cfg_unit = rng.random((self.n_cfg, self.max_links))

    # ------------------------------------------------------------------ decode
    def decode(self, x: np.ndarray) -> dict:
        """Map a raw design vector to (lengths, widths, base_x)."""
        x = np.asarray(x, float)
        if not self.variable_links:
            l = x[0:3].copy()
            w = np.full(3, x[3])
            base = x[4]
        else:
            n = int(np.clip(np.round(x[0]), 2, self.max_links))
            l = x[1:1 + n].copy()
            w = x[1 + self.max_links:1 + self.max_links + n].copy()
            base = x[-1]
        return {"lengths": l, "widths": w, "base_x": float(base), "n_links": len(l)}

    def canonical(self, x: np.ndarray) -> np.ndarray:
        """Zero out inactive variables so equivalent designs share one vector."""
        x = np.asarray(x, float).copy()
        if self.variable_links:
            n = int(np.clip(np.round(x[0]), 2, self.max_links))
            x[0] = n
            for j in range(n, self.max_links):
                x[1 + j] = self.xl[1 + j]
                x[1 + self.max_links + j] = self.xl[1 + self.max_links + j]
        return x

    # -------------------------------------------------------------- kinematics
    @staticmethod
    def _joint_limits(n: int):
        lo = np.full(n, np.deg2rad(-150.0))
        hi = np.full(n, np.deg2rad(150.0))
        lo[0], hi[0] = np.deg2rad(-10.0), np.deg2rad(190.0)
        return lo, hi

    @staticmethod
    def _fk(q: np.ndarray, l: np.ndarray, base: np.ndarray) -> np.ndarray:
        """q: (N, n) -> joint positions (N, n+1, 2), index 0 = shoulder."""
        ang = np.cumsum(q, axis=1)
        steps = np.stack([np.cos(ang) * l, np.sin(ang) * l], -1)
        pts = np.concatenate([np.zeros((q.shape[0], 1, 2)), np.cumsum(steps, 1)], 1)
        return pts + base

    def _feasible(self, pts: np.ndarray) -> np.ndarray:
        """Configuration is valid if every joint is above the table and no
        link segment enters the obstacle."""
        ok = np.all(pts[:, 1:, 1] >= 0.0, axis=1)
        if self.obstacle is not None:
            o = self.obstacle
            a, b = pts[:, :-1, :], pts[:, 1:, :]
            for t in np.linspace(0.0, 1.0, 6):
                p = a + t * (b - a)
                inside = ((p[..., 0] > o.xmin) & (p[..., 0] < o.xmax) &
                          (p[..., 1] > o.zmin) & (p[..., 1] < o.zmax))
                ok &= ~np.any(inside, axis=1)
        return ok

    def reach_miss(self, l: np.ndarray, base_x: float, return_detail=False):
        n = len(l)
        lo, hi = self._joint_limits(n)
        base = np.array([base_x, SHOULDER_H])
        q = lo + self._cfg_unit[:, :n] * (hi - lo)
        pts = self._fk(q, l, base)
        feas = self._feasible(pts)
        if not np.any(feas):
            return (1.0, None) if return_detail else 1.0
        qf, tip = q[feas], pts[feas, -1, :]
        d = np.linalg.norm(tip[:, None, :] - self.targets[None], axis=2)  # (Nf, T)
        q_t = qf[np.argmin(d, axis=0)].copy()                              # (T, n)
        # damped least squares refinement, vectorised over targets
        lam = 1e-3
        for _ in range(20):
            ang = np.cumsum(q_t, 1)
            tip_t = base + np.stack([(np.cos(ang) * l).sum(1), (np.sin(ang) * l).sum(1)], 1)
            err = self.targets - tip_t
            # Jacobian of planar chain: column j sums links j..n-1
            sx = np.cumsum((-np.sin(ang) * l)[:, ::-1], 1)[:, ::-1]
            sz = np.cumsum((np.cos(ang) * l)[:, ::-1], 1)[:, ::-1]
            J = np.stack([sx, sz], 1)                                      # (T, 2, n)
            JJt = J @ np.transpose(J, (0, 2, 1)) + lam * np.eye(2)
            dq = np.transpose(J, (0, 2, 1)) @ np.linalg.solve(JJt, err[..., None])
            q_t = np.clip(q_t + dq[..., 0], lo, hi)
        pts_t = self._fk(q_t, l, base)
        resid = np.linalg.norm(pts_t[:, -1, :] - self.targets, axis=1)
        reached = (resid < REACH_TOL) & self._feasible(pts_t)
        miss = 1.0 - reached.mean()
        if return_detail:
            return miss, {"q": q_t, "reached": reached, "resid": resid}
        return miss

    # ----------------------------------------------------------------- statics
    @staticmethod
    def _section(w):
        inner = np.maximum(w - 2 * WALL, 0.0)
        area = w ** 2 - inner ** 2
        I = (w ** 4 - inner ** 4) / 12.0
        return area, I

    def statics(self, l: np.ndarray, w: np.ndarray):
        """Worst case = arm stretched horizontally with 1 kg at the tip."""
        area, I = self._section(w)
        m_link = RHO_AL * area * l
        joint_s = np.concatenate([[0.0], np.cumsum(l)])           # joint positions along arm
        L = joint_s[-1]
        # point loads (position, force) and distributed link weights
        loads = [(L, LOAD_MASS * G)]
        for j in range(1, len(l)):
            loads.append((joint_s[j], MOTOR_MASS * G))
        torque = sum(s * f for s, f in loads) + float(np.sum(m_link * G * (joint_s[:-1] + l / 2)))
        # bending moment along the arm, integrate curvature for tip deflection
        segs = 25
        defl = 0.0
        for i in range(len(l)):
            s = joint_s[i] + (np.arange(segs) + 0.5) / segs * l[i]
            ds = l[i] / segs
            M = np.zeros_like(s)
            for sp, f in loads:
                M += f * np.clip(sp - s, 0, None)
            for k in range(len(l)):       # distributed self-weight of every link beyond s
                a, b = joint_s[k], joint_s[k + 1]
                q = m_link[k] * G / l[k]
                lo = np.clip(s, a, b)
                M += q * ((b - s) ** 2 - np.clip(lo - s, 0, None) ** 2) / 2 * (b > s)
            defl += np.sum(M / (E_AL * I[i]) * (L - s) * ds)
        # joint compliance
        for j in range(len(l)):
            sj = joint_s[j]
            Mj = sum(f * max(sp - sj, 0.0) for sp, f in loads)
            Mj += float(np.sum(m_link * G * np.clip(joint_s[:-1] + l / 2 - sj, 0, None)))
            defl += Mj / JOINT_K * (L - sj)
        return float(torque), float(defl * 1e3)

    # -------------------------------------------------------------- evaluate
    def evaluate_one(self, x: np.ndarray) -> np.ndarray:
        d = self.decode(x)
        miss = self.reach_miss(d["lengths"], d["base_x"])
        tau, sag = self.statics(d["lengths"], d["widths"])
        return np.array([miss, tau, sag])

    def evaluate(self, X: np.ndarray) -> np.ndarray:
        X = np.atleast_2d(X)
        return np.array([self.evaluate_one(x) for x in X])

    def sample(self, n: int, rng: np.random.Generator) -> np.ndarray:
        return self.xl + rng.random((n, self.n_var)) * (self.xu - self.xl)

    # --------------------------------------------------------- normalisation
    def calibrate_bounds(self, n: int = 3000, seed: int = 999):
        """Fix ideal/nadir from a large random sample so hypervolume is
        comparable across methods and seeds. Never uses optimiser output."""
        rng = np.random.default_rng(seed)
        F = self.evaluate(self.sample(n, rng))
        self.f_ideal = np.array([0.0, F[:, 1].min() * 0.9, F[:, 2].min() * 0.9])
        self.f_nadir = np.array([1.0, np.quantile(F[:, 1], 0.9), np.quantile(F[:, 2], 0.9)])
        return self.f_ideal, self.f_nadir

    def normalise(self, F: np.ndarray) -> np.ndarray:
        return (F - self.f_ideal) / (self.f_nadir - self.f_ideal)


def easy() -> ArmProblem:
    return ArmProblem(
        name="easy", n_var=5,
        xl=np.array([0.10, 0.10, 0.10, 0.02, -0.20]),
        xu=np.array([0.50, 0.50, 0.50, 0.08, 0.20]),
        var_names=["l1", "l2", "l3", "width", "base_x"],
        max_links=3, variable_links=False)


def medium() -> ArmProblem:
    L = 5
    xl = np.concatenate([[1.5], np.full(L, 0.08), np.full(L, 0.02), [-0.20]])
    xu = np.concatenate([[5.499], np.full(L, 0.40), np.full(L, 0.08), [0.20]])
    names = ["n_links"] + [f"l{i+1}" for i in range(L)] + [f"w{i+1}" for i in range(L)] + ["base_x"]
    # a shelf lip in front of the robot: targets behind/under it need dexterity
    return ArmProblem(
        name="medium", n_var=12, xl=xl, xu=xu, var_names=names,
        max_links=L, variable_links=True,
        obstacle=Obstacle(xmin=0.45, xmax=0.55, zmin=0.0, zmax=0.35))


PROBLEMS = {"easy": easy, "medium": medium}


def time_evaluation(problem: ArmProblem, n: int = 50, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    X = problem.sample(n, rng)
    t0 = time.perf_counter()
    problem.evaluate(X)
    return (time.perf_counter() - t0) / n
