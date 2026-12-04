import numpy as np
import pytest

from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.problems import easy, medium


@pytest.mark.parametrize("m", [2, 3])
def test_hv_matches_pymoo(m):
    from pymoo.indicators.hv import HV
    rng = np.random.default_rng(0)
    for n in (1, 5, 40, 200):
        F = rng.random((n, m))
        ref = np.full(m, 1.1)
        assert hypervolume(F, ref) == pytest.approx(HV(ref_point=ref)(F), rel=1e-9, abs=1e-12)


def test_hv_known_values():
    assert hypervolume(np.array([[0.5, 0.5, 0.5]]), np.ones(3)) == pytest.approx(0.125)
    assert hypervolume(np.array([[0.2, 0.8], [0.8, 0.2]]), np.ones(2)) == pytest.approx(0.2 * 0.8 + 0.6 * 0.2 + 0 )
    assert hypervolume(np.array([[1.2, 0.1, 0.1]]), np.ones(3)) == 0.0


def test_nondominated():
    F = np.array([[1, 1], [2, 2], [0.5, 3]])
    assert nondominated_mask(F).tolist() == [True, False, True]


def test_canonicalisation():
    p = medium()
    rng = np.random.default_rng(1)
    for x in p.sample(50, rng):
        c = p.canonical(x)
        assert np.array_equal(p.canonical(c), c)                       # idempotent
        assert c[0] == int(np.clip(np.round(x[0]), 2, p.max_links))
        assert np.array_equal(p.evaluate_one(x), p.evaluate_one(c))    # same physics
    # changing inactive link params does not change the design or the objectives
    x = p.sample(1, rng)[0]; x[0] = 2.0
    y = x.copy(); y[3:6] = 0.3; y[1 + 5 + 3:1 + 5 + 5] = 0.07
    assert np.array_equal(p.canonical(x), p.canonical(y))
    assert np.array_equal(p.evaluate_one(x), p.evaluate_one(y))
    e = easy()
    z = e.sample(1, rng)[0]
    assert np.array_equal(e.canonical(z), z)
