"""R3 spatial arm and R4 gripper (MuJoCo) tests."""
import numpy as np
import pytest

mujoco = pytest.importorskip("mujoco")
from robot_arm_bench.mujoco import grasp as GR
from robot_arm_bench.mujoco import spatial as SP
from robot_arm_bench.problems import G, LOAD_MASS, MOTOR_MASS


def _P():
    return SP.spatial()


def test_spatial_dimension_and_canonical():
    P = _P()
    assert P.n_var == 22
    x = P.sample(1, np.random.default_rng(0))[0]
    c = P.canonical(x)
    assert np.array_equal(P.canonical(c), c)
    x2 = x.copy(); n = int(np.round(x[0]))
    for col in P.inactive_cols(n):
        x2[col] = x2[col] * 0.5 + 0.01
    assert np.array_equal(P.canonical(x2), c)                       # inactive variables do not matter


def test_spatial_fk_equals_analytic_3d_fk():
    P = _P(); rng = np.random.default_rng(1)
    d = P.decode(P.sample(1, rng)[0])
    m, dd = SP.SpatialEvaluator(P).model(d)
    q = SP.JOINT_LO[:m.nq] + rng.random(m.nq) * (SP.JOINT_HI[:m.nq] - SP.JOINT_LO[:m.nq])
    dd.qpos[:] = q; mujoco.mj_kinematics(m, dd)
    l = np.concatenate([d["lengths"], [d["wrist"]]])
    # analytic: yaw about z, then planar pitch chain in the yawed x-z plane
    ang = np.cumsum(q[1:]); r = np.sum(np.cos(ang) * l); z = np.sum(np.sin(ang) * l)
    tip = np.array([d["base"][0] + r * np.cos(q[0]), d["base"][1] + r * np.sin(q[0]), SP.PEDESTAL_H + z])
    assert np.allclose(dd.site_xpos[m.site("tip").id], tip, atol=1e-9)


def test_spatial_static_torque_equals_gravity_torque_about_shoulder():
    P = _P(); d = P.decode(P.sample(1, np.random.default_rng(2))[0])
    ev = SP.SpatialEvaluator(P); m, dd = ev.model(d)
    peak = ev.static_peak(m, dd)                                      # all joints at q=0 (stretched along +x)
    tau_an, _ = P.statics3(d)
    assert peak[1] == pytest.approx(tau_an, rel=1e-9)                # shoulder pitch joint
    assert peak[0] == pytest.approx(0.0, abs=1e-9)                   # yaw axis vertical: gravity gives no torque


def test_spatial_deterministic_and_penalty_reason():
    P = _P(); X = P.sample(12, np.random.default_rng(3))
    a, b = P.evaluate(X[:3]), P.evaluate(X[:3])
    assert np.array_equal(a, b)
    reasons = set()
    for x in X:
        o = SP.SpatialEvaluator(P).evaluate_detail(x)
        if not o["valid"]:
            reasons.add(o["reason"]); assert np.array_equal(o["F"], SP.PENALTY3)
    assert reasons <= {"actuator_limit", "rest_collision", "non_finite_dynamics"} or all(r.startswith("compile") for r in reasons - {"actuator_limit", "rest_collision"})


def test_grasp_good_gripper_succeeds_bad_fails():
    good = np.array([0.08, 0.03, 1.0, 0.12, 30.0]); bad = np.array([0.04, 0.012, 0.05, 0.05, 2.0])
    assert GR.evaluate_grasp(good, 0, k=12)[0] <= 0.1
    assert GR.evaluate_grasp(bad, 0, k=12)[0] >= 0.9


def test_grasp_deterministic_given_seed_and_noisy_across_seeds():
    x = np.array([0.06, 0.02, 0.4, 0.09, 4.0])
    assert GR.evaluate_grasp(x, 3, k=6) == GR.evaluate_grasp(x, 3, k=6)
    vals = {GR.evaluate_grasp(x, s, k=6)[0] for s in range(8)}
    assert len(vals) > 1                                                # genuinely noisy objective


def test_grasp_force_monotone_trend_and_mass_analytic():
    base = np.array([0.08, 0.03, 1.0, 0.12, 30.0])
    f_low = GR.evaluate_grasp(np.r_[base[:4], 1.0], 0, k=12)[0]
    f_hi = GR.evaluate_grasp(np.r_[base[:4], 15.0], 0, k=12)[0]
    assert f_low > f_hi
    assert GR.gripper_mass_g(base) == pytest.approx(1000 * (GR.PALM_M + 2 * GR.FINGER_RHO * GR.FINGER_T * 0.03 * 0.08 + GR.ACT_KG_PER_N * 30.0))
