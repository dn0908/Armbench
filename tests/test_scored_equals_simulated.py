"""Audit: the point a method scores (acquisition, surrogate prediction, evaluation) must be the CANONICAL design
that is simulated. Found in the BoTorch relaxation (log-qEHVI -1.6 at the relaxed optimum vs -15.7 at the
canonical design actually simulated); these tests check every method for the same mismatch."""
import numpy as np
import pytest

from methods.base import METHODS, to_u, to_x
from robot_arm_bench.problems import PROBLEMS


def _prob(name="medium"):
    p = PROBLEMS[name]()
    rng = np.random.default_rng(0)
    F = p.evaluate(p.sample(300, rng))
    p.f_ideal = np.array([0.0, 0.9 * F[:, 1].min(), 0.9 * F[:, 2].min()])
    p.f_nadir = np.array([1.0, np.quantile(F[:, 1], .9), np.quantile(F[:, 2], .9)])
    return p


def _canon_u(p, U):
    return to_u(p, to_x(p, np.reshape(U, (-1, p.n_var))))


def _is_canonical(p, U, atol=1e-9):
    U = np.reshape(np.asarray(U, float), (-1, p.n_var))
    return np.abs(_canon_u(p, U) - U).max() <= atol


# ---------------------------------------------------------------- simulator inputs, every method
@pytest.mark.parametrize("method", ["random", "nsga2", "gp_bo", "sa_nsga2"])
def test_numpy_methods_simulate_canonical_and_score_canonical(method, monkeypatch):
    from robot_arm_bench.surrogates import GP
    p = _prob()
    sim_in, gp_in = [], []
    orig_eval = p.evaluate_one
    monkeypatch.setattr(p, "evaluate_one", lambda x: (sim_in.append(np.array(x)), orig_eval(x))[1])
    orig_pred = GP.predict
    monkeypatch.setattr(GP, "predict", lambda self, X: (gp_in.append(np.array(X)), orig_pred(self, X))[1])
    METHODS[method](p, 40, 1)
    assert all(np.array_equal(p.canonical(x), x) for x in sim_in)          # simulator only sees canonical designs
    for X in gp_in:                                                          # surrogate only scores canonical designs
        assert _is_canonical(p, X), f"{method}: surrogate scored a non-canonical point"


def test_pymoo_simulates_canonical():
    from methods.lib import pymoo_nsga2
    p = _prob()
    sim_in = []
    orig_eval = p.evaluate_one
    p.evaluate_one = lambda x: (sim_in.append(np.array(x)), orig_eval(x))[1]
    pymoo_nsga2(p, 60, 2)
    assert all(np.array_equal(p.canonical(x), x) for x in sim_in)
    # note: pymoo individuals keep neutral (inactive) genes; the fitness they receive is that of the canonical design


def test_reevaluation_gap_scores_canonical():
    import importlib.util, os
    spec = importlib.util.spec_from_file_location("rb", os.path.join(os.path.dirname(__file__), "..", "scripts", "run_benchmark.py"))
    rb = importlib.util.module_from_spec(spec); spec.loader.exec_module(rb)
    p = _prob()
    r = METHODS["random"](p, 30, 0)
    seen = []

    class Rec:
        def predict(self, Z):
            seen.append(np.array(Z)); n = len(np.atleast_2d(Z)); return np.zeros((n, 3)), np.ones((n, 3))
    rb.reevaluation_gap(p, r["X"], r["F"], 0, own_surrogate=lambda U, F: Rec())
    assert seen and all(_is_canonical(p, Z) for Z in seen)


# ---------------------------------------------------------------- BoTorch
def _record_acq_inputs(monkeypatch):
    from botorch.acquisition.multi_objective import logei
    seen = []
    orig = logei.qLogExpectedHypervolumeImprovement.forward

    def fwd(self, X):
        seen.append(X.detach().cpu().numpy().reshape(-1, X.shape[-1]))
        return orig(self, X)
    monkeypatch.setattr(logei.qLogExpectedHypervolumeImprovement, "forward", fwd)
    return seen


@pytest.mark.slow
@pytest.mark.parametrize("q", [1, 2])
def test_botorch_mixed_scores_exactly_the_canonical_design(q, monkeypatch):
    import methods.lib as ml
    monkeypatch.setattr(ml, "DEVICE", "cpu")
    p = _prob()
    seen = _record_acq_inputs(monkeypatch)
    ml.botorch_bo(p, 25 + 2 * q, 3, q=q, acq="ehvi", num_restarts=2, raw_samples=16, mc_samples=16)
    U = np.vstack(seen)
    assert len(U) > 100
    assert _is_canonical(p, U), "acquisition scored a point that differs from the design that is simulated"
    # same acquisition value: value at the scored point == value at its canonical version (identical points)
    assert np.abs(_canon_u(p, U) - U).max() <= 1e-9


@pytest.mark.slow
def test_botorch_relaxed_ablation_has_the_mismatch(monkeypatch):
    """Documents the pitfall: with the relaxed handling the scored point is NOT the simulated design."""
    import methods.lib as ml
    monkeypatch.setattr(ml, "DEVICE", "cpu")
    p = _prob()
    seen = _record_acq_inputs(monkeypatch)
    ml.botorch_bo(p, 27, 3, q=1, acq="ehvi", n_links_mode="relaxed", num_restarts=2, raw_samples=16, mc_samples=16)
    assert not _is_canonical(p, np.vstack(seen))


def test_fixed_features_are_canonical():
    from methods.lib import fixed_features_for
    p = _prob()
    for n in range(2, p.max_links + 1):
        ff = fixed_features_for(p, n)
        U = np.random.default_rng(n).random((50, p.n_var))
        for c, v in ff.items():
            U[:, c] = v
        assert _is_canonical(p, U)
        assert len(ff) == 1 + 2 * (p.max_links - n)
