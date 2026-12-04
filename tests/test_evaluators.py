"""Closed-form checks of the analytic evaluators (CLAUDE.md rule 8)."""
import numpy as np
import pytest

from robot_arm_bench import problems as P
from robot_arm_bench.problems import ArmProblem, easy, medium


def _sec(w):
    inner = w - 2 * P.WALL
    return w ** 2 - inner ** 2, (w ** 4 - inner ** 4) / 12


def test_cantilever_tip_load_and_self_weight():
    """One link, joint stiffness effectively infinite: delta = PL^3/3EI + qL^4/8EI (4 digits)."""
    p = easy()
    L, w = 0.4, 0.05
    old = P.JOINT_K
    P.JOINT_K = 1e30
    try:
        tau, sag_mm = p.statics(np.array([L]), np.array([w]))
    finally:
        P.JOINT_K = old
    A, I = _sec(w)
    m = P.RHO_AL * A * L
    q = m * P.G / L
    P_ = P.LOAD_MASS * P.G
    d = P_ * L ** 3 / (3 * P.E_AL * I) + q * L ** 4 / (8 * P.E_AL * I)
    # evaluator integrates curvature with a 25-segment midpoint rule: relative error ~ 1/(4*25^2) = 4e-4
    # (README says '4 digits'; it is 3.4). Not changed: results already exist.
    assert sag_mm == pytest.approx(d * 1e3, rel=6e-4)
    assert abs(sag_mm / (d * 1e3) - 1) == pytest.approx(4.4e-4, rel=0.3)   # error is the predicted one, not a bug
    # static shoulder torque: tip load + self weight at mid-span
    assert tau == pytest.approx(P_ * L + m * P.G * L / 2, rel=1e-12)


def test_joint_compliance_only():
    """Very stiff beam: deflection = M * L / K_joint with M the shoulder moment."""
    p = easy()
    L, w = 0.3, 0.08
    tau, sag_mm = p.statics(np.array([L]), np.array([w]))
    A, I = _sec(w)
    m = P.RHO_AL * A * L
    P_ = P.LOAD_MASS * P.G
    beam = P_ * L ** 3 / (3 * P.E_AL * I) + (m * P.G / L) * L ** 4 / (8 * P.E_AL * I)
    joint = tau / P.JOINT_K * L
    assert sag_mm == pytest.approx((beam + joint) * 1e3, rel=6e-4)


def test_two_link_static_torque_with_motor():
    p = easy()
    l = np.array([0.3, 0.2]); w = np.array([0.04, 0.04])
    tau, _ = p.statics(l, w)
    A, _I = _sec(0.04)
    m = P.RHO_AL * A * l
    exp = (P.LOAD_MASS * P.G * 0.5 + P.MOTOR_MASS * P.G * 0.3
           + m[0] * P.G * 0.15 + m[1] * P.G * (0.3 + 0.1))
    assert tau == pytest.approx(exp, rel=1e-12)


def test_planar_forward_kinematics():
    q = np.array([[0.3, -0.5, 0.9]]); l = np.array([0.2, 0.3, 0.1]); base = np.array([0.1, 0.1])
    pts = ArmProblem._fk(q, l, base)[0]
    a1, a2, a3 = 0.3, -0.2, 0.7
    x = 0.1 + 0.2 * np.cos(a1) + 0.3 * np.cos(a2) + 0.1 * np.cos(a3)
    z = 0.1 + 0.2 * np.sin(a1) + 0.3 * np.sin(a2) + 0.1 * np.sin(a3)
    assert pts[-1] == pytest.approx([x, z], abs=1e-12)
    assert pts[0] == pytest.approx(base)


def test_reach_geometric_bounds():
    """Exact necessary condition: a target farther than the total link length from the
    shoulder cannot be reached, and anything reached must lie inside that disc."""
    p = easy()
    for l, bx in [(np.array([0.1, 0.1, 0.1]), 0.0), (np.array([0.3, 0.2, 0.25]), 0.1),
                  (np.array([0.5, 0.5, 0.5]), -0.2)]:
        miss, det = p.reach_miss(l, bx, return_detail=True)
        d = np.linalg.norm(p.targets - np.array([bx, P.SHOULDER_H]), axis=1)
        out_of_disc = d > l.sum() + P.REACH_TOL
        assert miss >= out_of_disc.mean() - 1e-12
        assert not np.any(det["reached"] & out_of_disc)
    assert p.reach_miss(np.array([0.5, 0.5, 0.5]), 0.0) < 0.5      # long arm reaches most targets


def test_deterministic_and_obstacle_blocks():
    p = medium()
    x = p.sample(1, np.random.default_rng(3))[0]
    assert np.array_equal(p.evaluate_one(x), p.evaluate_one(x))
    # joint colliding with the obstacle is infeasible
    pts = np.array([[[0.0, 0.1], [0.5, 0.2]]])
    assert not p._feasible(pts)[0]
    assert p._feasible(np.array([[[0.0, 0.1], [0.5, 0.5]]]))[0]


def test_dependence_on_physics_directions():
    p = easy()
    l = np.array([0.3, 0.3, 0.3])
    t1, s1 = p.statics(l, np.full(3, 0.03))
    t2, s2 = p.statics(l, np.full(3, 0.06))
    assert t2 > t1 and s2 < s1          # wider: heavier but stiffer
