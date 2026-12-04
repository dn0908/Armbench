import numpy as np
import pytest

from robot_arm_bench.evaluator import SimBudget, default_n0, initial_design
from robot_arm_bench.hv import hypervolume
from methods.base import METHODS
from robot_arm_bench.problems import PROBLEMS


def _prob(name):
    p = PROBLEMS[name]()
    rng = np.random.default_rng(0)
    F = p.evaluate(p.sample(300, rng))
    p.f_ideal = np.array([0.0, 0.9 * F[:, 1].min(), 0.9 * F[:, 2].min()])
    p.f_nadir = np.array([1.0, np.quantile(F[:, 1], .9), np.quantile(F[:, 2], .9)])
    return p


def test_simbudget_dedup_and_exact_budget():
    p = _prob("medium")
    ev = SimBudget(p, 5)
    x = p.sample(1, np.random.default_rng(0))[0]
    x[0] = 2.0
    y = x.copy(); y[3:6] = 0.3                         # canonically identical
    ev.evaluate(np.array([x, y, x]))
    assert ev.n_sims == 1 and ev.n_dup == 2


@pytest.mark.parametrize("name", ["easy", "medium"])
def test_shared_initial_design(name):
    p = PROBLEMS[name]()
    a, b = initial_design(p, 3), initial_design(p, 3)
    assert a.shape == (default_n0(p), p.n_var) and np.array_equal(a, b)
    assert not np.array_equal(a, initial_design(p, 4))


@pytest.mark.parametrize("method", ["random", "nsga2", "gp_bo", "sa_nsga2"])
def test_numpy_methods_budget_init_unique(method):
    p = _prob("medium")
    r = METHODS[method](p, 40, 1)
    assert r["X"].shape[0] == r["F"].shape[0] == 40
    assert np.array_equal(r["X"][:25], initial_design(p, 1))
    assert len({x.tobytes() for x in r["X"]}) == 40          # no design simulated twice


def test_library_methods_budget_init_unique():
    from methods.lib import botorch_ehvi_q5, pymoo_nsga2
    p = _prob("medium")
    small = dict(num_restarts=2, raw_samples=16, mc_samples=16)     # cheap acquisition settings for a unit test
    for fn, kw in [(pymoo_nsga2, {"pop": 20}), (pymoo_nsga2, {"pop": 50}), (botorch_ehvi_q5, small)]:
        n = 32 if fn is botorch_ehvi_q5 else 60
        r = fn(p, n, 2, **kw)
        assert r["X"].shape[0] == n
        assert np.array_equal(r["X"][:25], initial_design(p, 2))
        assert len({x.tobytes() for x in r["X"]}) == n


def test_pymoo_integer_nlinks():
    from methods.lib import pymoo_nsga2
    p = _prob("medium")
    r = pymoo_nsga2(p, 80, 0)
    n = r["X"][:, 0]
    assert np.all(n == np.round(n)) and n.min() >= 2 and n.max() <= 5


def test_log_transform_flag_roundtrip():
    from robot_arm_bench.surrogates import GP, MultiSurrogate
    rng = np.random.default_rng(0)
    U = rng.random((30, 2)); F = np.stack([U[:, 0], 10 ** (1 + U[:, 1]), 100 * (1 + U[:, 0])], 1)
    s = MultiSurrogate(lambda: GP(2, seed=0), 3, log_cols=(1, 2)).fit(U, F)
    m, sd = s.predict(U)
    assert np.allclose(m, F, rtol=0.05, atol=0.05) and np.all(sd >= 0)


@pytest.mark.slow
def test_numpy_vs_library_nsga2_similar_on_easy():
    """Cross-check (rule 4): library and numpy NSGA-II agree on the easy problem to within ~3 SE."""
    from methods.lib import pymoo_nsga2
    p = _prob("easy")
    f = lambda r: hypervolume(p.normalise(r["F"]), np.full(3, 1.1))  # noqa: E731
    a = np.array([f(METHODS["nsga2"](p, 100, s)) for s in range(6)])
    b = np.array([f(pymoo_nsga2(p, 100, s)) for s in range(6)])
    se = np.sqrt(a.var(ddof=1) / 6 + b.var(ddof=1) / 6)
    assert abs(a.mean() - b.mean()) < max(3 * se, 0.03)
