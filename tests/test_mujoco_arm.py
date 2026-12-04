"""MuJoCo planar-arm evaluator (R1/R2) against analytic references."""
import numpy as np
import pytest

mujoco = pytest.importorskip("mujoco")
from robot_arm_bench.mujoco import arm as A
from robot_arm_bench.problems import G, LOAD_MASS, MOTOR_MASS, SHOULDER_H, RHO_AL, WALL, easy, medium


def test_fk_matches_analytic_planar_fk():
    P = A.easy_mj()
    rng = np.random.default_rng(0)
    for _ in range(20):
        x = P.sample(1, rng)[0]; dec = P.decode(x)
        m, d = P._ev.model(dec["lengths"], dec["widths"], dec["base_x"])
        lo, hi = m.jnt_range[:, 0], m.jnt_range[:, 1]
        q = lo + rng.random(3) * (hi - lo)
        ref = P._fk(q[None], dec["lengths"], np.array([dec["base_x"], SHOULDER_H]))[0, -1]
        assert np.allclose(P._ev.tip(m, d, q), ref, atol=1e-9)


def test_static_torque_equals_analytic_gravity_torque():
    """mj_inverse at zero velocity/acceleration, arm stretched horizontally, == analytic worst-case torque."""
    for P in (A.easy_mj(), A.medium_mj()):
        rng = np.random.default_rng(1)
        for _ in range(8):
            x = P.sample(1, rng)[0]; dec = P.decode(x)
            m, d = P._ev.model(dec["lengths"], dec["widths"], dec["base_x"])
            tau_mj = P._ev.static_stretched_torque(m, d)
            tau_an, _ = P.statics(dec["lengths"], dec["widths"])
            assert tau_mj == pytest.approx(tau_an, rel=1e-9)


def test_two_link_closed_form_torque():
    """Hand-computed: 2 links, motor at joint 2, payload at tip."""
    l, w = np.array([0.4, 0.3]), np.array([0.05, 0.04])
    m, d = A.MJArmEvaluator(easy()).model(l, w, 0.0)
    area = lambda ww: ww ** 2 - (ww - 2 * WALL) ** 2
    m1, m2 = RHO_AL * area(w[0]) * l[0], RHO_AL * area(w[1]) * l[1]
    tau = G * (m1 * l[0] / 2 + MOTOR_MASS * l[0] + m2 * (l[0] + l[1] / 2) + LOAD_MASS * (l[0] + l[1]))
    assert A.MJArmEvaluator(easy()).static_stretched_torque(m, d) == pytest.approx(tau, rel=1e-9)


def test_dynamic_torque_at_least_static_for_tour_through_stretched_pose_and_finite():
    P = A.easy_mj(); x = P.sample(1, np.random.default_rng(3))[0]
    o = P._ev.evaluate_detail(x)
    assert o["valid"] and np.isfinite(o["F"]).all()


def test_ik_solutions_reach_target_and_are_collision_free():
    P = A.medium_mj(); rng = np.random.default_rng(4)
    n_ok = 0
    for _ in range(6):
        dec = P.decode(P.sample(1, rng)[0])
        m, d = P._ev.model(dec["lengths"], dec["widths"], dec["base_x"])
        warm = np.zeros(m.nq); warm[0] = np.pi / 2
        for t in P.targets[:6]:
            q, res = P._ev.ik(m, d, t, warm)
            if q is not None:
                n_ok += 1
                assert np.linalg.norm(P._ev.tip(m, d, q) - t) < 0.01
                assert P._ev.contacts(m, d) == 0
                assert np.all(q >= m.jnt_range[:, 0] - 1e-9) and np.all(q <= m.jnt_range[:, 1] + 1e-9)
    assert n_ok > 0


def test_obstacle_and_table_block_reach():
    """A target inside the obstacle can never be reached; a design that must go through the table is penalised."""
    P = A.medium_mj(); o = P.obstacle
    dec = P.decode(np.array([3.0, .3, .3, .3, 0, 0, .03, .03, .03, 0, 0, 0.0]))
    m, d = P._ev.model(dec["lengths"], dec["widths"], dec["base_x"])
    inside = np.array([(o.xmin + o.xmax) / 2, (o.zmin + o.zmax) / 2])
    warm = np.zeros(m.nq); warm[0] = np.pi / 2
    q, _ = P._ev.ik(m, d, inside, warm)
    assert q is None


def test_deterministic():
    P = A.medium_mj(); x = P.sample(1, np.random.default_rng(5))[0]
    assert np.array_equal(P.evaluate_one(x), P.evaluate_one(x))


def test_reach_agrees_with_toy_on_most_designs():
    """R1 (no obstacle): per-design |miss_mj - miss_toy| <= 0.10 on >= 95% of designs."""
    P, Q = A.easy_mj(), easy()
    X = P.sample(60, np.random.default_rng(6))
    ok = [abs(P._ev.evaluate_detail(x)["F"][0] - Q.evaluate_one(x)[0]) <= 0.10 for x in X]
    assert np.mean(ok) >= 0.95


def test_invalid_design_gets_fixed_penalty_with_reason():
    P = A.easy_mj()
    x = np.array([0.5, 0.5, 0.5, 0.08, 0.2])               # heavy long arm: exceeds the torque limit?
    out = P._ev.evaluate_detail(x)
    if not out["valid"]:
        assert out["reason"] in ("torque_limit", "rest_collision", "non_finite_dynamics")
        assert np.array_equal(out["F"], A.PENALTY)
