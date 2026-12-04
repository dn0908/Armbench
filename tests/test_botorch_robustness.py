"""Failure handling of the BoTorch baseline: no random-design fallback ever; every recovery is counted."""
import numpy as np
import pytest

import methods.lib as ml
from robot_arm_bench.problems import PROBLEMS

SMALL = dict(num_restarts=2, raw_samples=16, mc_samples=16)


def _prob(name="easy"):
    p = PROBLEMS[name]()
    F = p.evaluate(p.sample(300, np.random.default_rng(0)))
    p.f_ideal = np.array([0.0, 0.9 * F[:, 1].min(), 0.9 * F[:, 2].min()])
    p.f_nadir = np.array([1.0, np.quantile(F[:, 1], .9), np.quantile(F[:, 2], .9)])
    return p


@pytest.fixture(autouse=True)
def cpu(monkeypatch):
    monkeypatch.setattr(ml, "DEVICE", "cpu")


def test_acquisition_failure_uses_retries_then_pool_never_random(monkeypatch):
    import botorch.optim as bo
    calls = {"n": 0}

    def boom(*a, **k):
        calls["n"] += 1
        raise RuntimeError("synthetic optimiser failure")
    monkeypatch.setattr(bo, "optimize_acqf", boom)
    p = _prob()
    r = ml.botorch_bo(p, 24, 1, q=1, **SMALL)
    m = r["meta"]
    assert r["X"].shape[0] == 24
    assert m["n_acq_fail"] == ml.ACQ_ATTEMPTS * 4 and m["n_acq_pool"] == 4 and m["n_random_fallback"] == 0
    assert len({x.tobytes() for x in r["X"]}) == 24
    # the pool fallback candidates are acquisition-ranked, not random: they must be canonical designs in bounds
    assert np.all(r["X"] >= p.xl - 1e-12) and np.all(r["X"] <= p.xu + 1e-12)


def test_fit_failure_recovered_with_more_jitter(monkeypatch):
    orig = ml._fit_model
    state = {"n": 0}

    def flaky(U, Y, dev, problem=None, warm=None):      # `warm` kwarg added to _fit_model after this test was written
        state["n"] += 1
        if state["n"] % 3 != 0:                      # first two attempts of every iteration fail
            raise RuntimeError("NotPSD (synthetic)")
        return orig(U, Y, dev)
    monkeypatch.setattr(ml, "_fit_model", flaky)
    r = ml.botorch_bo(_prob(), 23, 2, q=1, **SMALL)
    m = r["meta"]
    assert m["n_fit_recovered"] >= 1 and m["n_fit_fail"] >= 2 and m["n_random_fallback"] == 0


def test_duplicate_cap_switches_to_next_best_candidates(monkeypatch):
    """Force the optimiser to return an already simulated design: after DUP_RETRY_CAP retries the pool is used."""
    import botorch.optim as bo
    state = {}

    def dup(a, bounds, q, **k):
        import torch
        return state["x"].repeat(q, 1), None
    monkeypatch.setattr(bo, "optimize_acqf", dup)
    p = _prob()
    from robot_arm_bench.evaluator import initial_design
    from methods.base import to_u
    import torch
    X0 = initial_design(p, 3)
    state["x"] = torch.as_tensor(to_u(p, X0[:1]), dtype=torch.float64)
    monkeypatch.setattr(ml, "DUP_RETRY_CAP", 5)
    r = ml.botorch_bo(p, len(X0) + 2, 3, q=1, **SMALL)
    m = r["meta"]
    assert m["n_dup_cap_pool"] >= 2 and m["n_random_fallback"] == 0
    assert m["n_dup_retry"] >= 5 * 2
    assert len({x.tobytes() for x in r["X"]}) == len(X0) + 2


def test_failure_log_written(tmp_path, monkeypatch):
    import botorch.optim as bo
    from robot_arm_bench.evaluator import SimBudget
    monkeypatch.setattr(bo, "optimize_acqf", lambda *a, **k: (_ for _ in ()).throw(ValueError("x")))
    monkeypatch.setattr(SimBudget, "progress_dir", str(tmp_path)); monkeypatch.setattr(SimBudget, "progress_tag", "t")
    ml.botorch_bo(_prob(), 22, 0, q=1, **SMALL)
    lines = (tmp_path / "t.failures.jsonl").read_text().splitlines()
    assert lines and "ValueError" in lines[0] and "Traceback" in lines[0]
