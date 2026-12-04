"""Library implementations used for the final numbers (CLAUDE.md rule 4):
BoTorch qLogNEHVI (q=1, q=5) and pymoo NSGA-II (mixed-integer n_links).
Same run(problem, budget, seed, **kw) interface and the same shared initial
design / SimBudget accounting as methods.base (which stay as cross-checks).
"""
from __future__ import annotations

import os
import warnings

import numpy as np

from robot_arm_bench.evaluator import SimBudget, initial_design
from methods.base import to_u, to_x
from robot_arm_bench.protocol import PRIMARY_REF, REFS

LOG_SHIFT = 0.5     # log(Fn + shift): Fn >= ~0.1 near the ideal, so no clamping/ties (a 1e-3 clamp hung BoTorch's box decomposition)


DEVICE = os.environ.get("BENCH_BO_DEVICE", "cuda")   # "cuda" | "cpu"; float64 either way


def _torch():
    """float64, ONE CPU thread in this worker (set here, not only via OMP_NUM_THREADS), deterministic ops
    (warn_only on CUDA, where some kernels have no deterministic variant)."""
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    import torch
    torch.set_default_dtype(torch.float64)
    torch.set_num_threads(1)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    torch.use_deterministic_algorithms(True, warn_only=DEVICE == "cuda")
    return torch


def _dev():
    torch = _torch()
    return torch.device("cuda" if DEVICE == "cuda" and torch.cuda.is_available() else "cpu")


# ------------------------------------------------------------------ BoTorch
# NOTE (DEVIATIONS.md): no log-transform ablation for BoTorch. In log space many designs tie in torque/sag and
# BoTorch's box decomposition stalled on the ties; the ablation is kept for the sklearn-GP methods only.
def _fit_model(U, Y, dev, problem=None, warm=None):   # `problem` kept for call compatibility; the model sees canonical inputs only
    """One SingleTaskGP per objective (ModelListGP), noise fitted, outcomes standardised, inputs in the unit cube.
    float64 on `dev`."""
    torch = _torch()
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import ModelListGP, SingleTaskGP
    from botorch.models.transforms.outcome import Standardize
    from gpytorch.mlls import SumMarginalLogLikelihood
    Ut = torch.as_tensor(U, dtype=torch.float64, device=dev)
    models = [SingleTaskGP(Ut, torch.as_tensor(Y[:, j:j + 1], dtype=torch.float64, device=dev),
                           outcome_transform=Standardize(m=1)) for j in range(Y.shape[1])]
    model = ModelListGP(*models)
    if warm is not None:        # warm start: hyper-parameters (lengthscales, outputscale, noise) of the previous iteration's fit
        for m, sd in zip(models, warm):
            m.load_state_dict({k: v for k, v in sd.items() if "outcome_transform" not in k and "train_" not in k}, strict=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit_gpytorch_mll(SumMarginalLogLikelihood(model.likelihood, model))
    return model


JITTER_LEVELS = (None, 1e-6, 1e-4)      # gpytorch Cholesky jitter: default (1e-8 in float64), then larger


def _fit_robust(U, Y, dev, stats, seed, it, nsim, warm=None):
    """GP fit with graded recovery: default settings, then larger Cholesky jitter (BoTorch's fit already retries
    random hyper-parameter restarts internally). Every failure is logged with its traceback and counted."""
    import gpytorch
    last = None
    for lv, jit in enumerate(JITTER_LEVELS):
        try:
            if jit is None:
                model = _fit_model(U, Y, dev, warm=warm if lv == 0 else None)
            else:
                with gpytorch.settings.cholesky_jitter(float_value=jit, double_value=jit):
                    model = _fit_model(U, Y, dev)
            if lv:
                stats["n_fit_recovered"] += 1
            return model, jit
        except Exception as e:
            stats["n_fit_fail"] += 1
            _log_failure(seed, it, f"gp_fit_L{lv}", e, nsim)
            last = e
            _free_gpu()
    raise RuntimeError("GP fit failed at every jitter level") from last


def _free_gpu():
    torch = _torch()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def _pool_candidates(a, problem, bounds, k, seen, dev, seed, it, n_pool=4096):
    """Next-best candidates of the acquisition: score a fresh Sobol pool (canonical designs, n_links fixed per value
    for variable-link problems) with the acquisition function and return the k best not-yet-simulated designs
    (distinct). Used only when optimisation fails or the duplicate cap is hit. Never random designs."""
    torch = _torch()
    from torch.quasirandom import SobolEngine
    n_var = problem.n_var
    P = SobolEngine(n_var, scramble=True, seed=int(seed * 7919 + it + 17)).draw(n_pool).to(torch.float64).numpy()
    if problem.variable_links:                  # make every pool point canonical for its (rounded) n_links
        P[:, 0] = P[:, 0]
    X = np.array([problem.canonical(problem.xl + u * (problem.xu - problem.xl)) for u in P])
    Uc = to_u(problem, X)
    keep = np.array([x.tobytes() not in seen for x in X])
    Uc = Uc[keep]
    vals = []
    with torch.no_grad():
        for i in range(0, len(Uc), 256):
            vals.append(a(torch.as_tensor(Uc[i:i + 256], dtype=torch.float64, device=dev).unsqueeze(1)).cpu().numpy())
    vals = np.concatenate(vals)
    order = np.argsort(-vals)
    out, seen_local = [], set()
    for i in order:
        b = Uc[i].tobytes()
        if b not in seen_local:
            seen_local.add(b); out.append(Uc[i])
        if len(out) == k:
            break
    return np.array(out)


def botorch_predictor(problem):
    """Factory (U, F_raw) -> predictor with predict(U) -> (mean, std) in raw units, same GP as the BO methods.
    Used for the own-surrogate re-evaluation gap."""
    def make(U, F):
        torch = _torch()
        dev = _dev()
        model = _fit_model(U, problem.normalise(F), dev, problem)
        span = problem.f_nadir - problem.f_ideal

        class P:
            def predict(self, Z):
                with torch.no_grad():
                    post = model.posterior(torch.as_tensor(np.atleast_2d(Z), dtype=torch.float64, device=dev))
                    m, v = post.mean.cpu().numpy(), post.variance.cpu().numpy()
                return m * span + problem.f_ideal, np.sqrt(v) * span
        return P()
    return make


DUP_RETRY_CAP = 20      # consecutive all-duplicate proposals before the acquisition's next-best candidates are used
ACQ_ATTEMPTS = 3        # optimisation attempts (fresh raw samples each) before the pool fallback


def _log_failure(seed, it, stage, exc, nsim, extra=None):
    """Append one JSON line (exception type, message, traceback) per failure to <progress_dir>/<tag>.failures.jsonl."""
    import json, traceback
    d = getattr(SimBudget, "progress_dir", None)
    if not d:
        return
    rec = dict(seed=seed, it=it, stage=stage, nsim=nsim, type=type(exc).__name__, msg=str(exc)[:500],
               tb="".join(traceback.format_exception(type(exc), exc, exc.__traceback__))[-3000:], **(extra or {}))
    with open(os.path.join(d, f"{getattr(SimBudget, 'progress_tag', 'run')}.failures.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")


def fixed_features_for(problem, n):
    """{column: unit-cube value} fixing n_links = n and every inactive link variable at its canonical value."""
    ff = {0: float((n - problem.xl[0]) / (problem.xu[0] - problem.xl[0]))}
    for j in range(n, problem.max_links):
        ff[1 + j] = 0.0
        ff[1 + problem.max_links + j] = 0.0
    return ff


def botorch_bo(problem, budget, seed, q=1, acq="ehvi", n0=None,
               num_restarts=10, raw_samples=512, mc_samples=128, n_links_mode="mixed", warm_start=False, **kw):
    """Multi-objective BO with BoTorch on normalised objectives (protocol normalisation), maximising -f,
    reference point = primary HV reference.
      acq="ehvi"  : qLogExpectedHypervolumeImprovement, observed Pareto front partitioning. MAIN method for the
                    deterministic regimes R1-R3 (evaluator has no noise).
      acq="nehvi" : qLogNoisyExpectedHypervolumeImprovement (noisy-regime method; run on easy as an extra).
    Standard settings (BoTorch tutorial values): 10 restarts, 512 raw samples, 128 MC samples, batch_limit 5,
    maxiter 200. Candidates are optimised in the relaxed unit cube and mapped through to_x (rounds n_links,
    canonicalises inactive links). q > 1: sequential greedy batch."""
    if kw.get("log_transform"):
        raise ValueError("log_transform is not supported for BoTorch (tied values break the box decomposition)")
    torch = _torch()
    from botorch.acquisition.multi_objective.logei import (qLogExpectedHypervolumeImprovement,
                                                           qLogNoisyExpectedHypervolumeImprovement)
    from botorch.optim import optimize_acqf, optimize_acqf_mixed
    from botorch.sampling.normal import SobolQMCNormalSampler
    from botorch.utils.multi_objective.box_decompositions.non_dominated import FastNondominatedPartitioning
    dev = _dev()
    torch.manual_seed(seed)
    ev = SimBudget(problem, budget)
    ev.evaluate(initial_design(problem, seed, n0)[:budget])
    ref = torch.full((problem.n_obj,), -float(REFS[PRIMARY_REF][0]), dtype=torch.float64, device=dev)
    bounds = torch.stack([torch.zeros(problem.n_var), torch.ones(problem.n_var)]).to(torch.float64).to(dev)
    stats = dict(n_acq_fail=0, n_fit_fail=0, n_fit_recovered=0, n_acq_pool=0, n_dup_cap_pool=0, n_dup_retry=0)
    consec_dup = 0
    warm = None
    for it in range(50 * budget):
        if ev.remaining <= 0:
            break
        torch.manual_seed(seed * 100003 + it)
        U = to_u(problem, np.array(ev.X))
        Y = -problem.normalise(np.array(ev.F))                  # maximise
        model, jit = _fit_robust(U, Y, dev, stats, seed, it, ev.n_sims, warm=warm)
        if warm_start:
            warm = [{k: v.detach().clone() for k, v in m.state_dict().items()} for m in model.models]
        sampler = SobolQMCNormalSampler(torch.Size([mc_samples]), seed=seed * 7919 + it)
        Yt = torch.as_tensor(Y, dtype=torch.float64, device=dev)
        if acq == "ehvi":
            a = qLogExpectedHypervolumeImprovement(
                model, ref_point=ref, sampler=sampler,
                partitioning=FastNondominatedPartitioning(ref_point=ref, Y=Yt))
        else:
            a = qLogNoisyExpectedHypervolumeImprovement(
                model, ref_point=ref, X_baseline=torch.as_tensor(U, dtype=torch.float64, device=dev),
                sampler=sampler, prune_baseline=True)
        k = min(q, ev.remaining)
        def optimise(attempt):
            torch.manual_seed(seed * 100003 + it * 31 + attempt)     # fresh raw samples / restarts on every retry
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                if problem.variable_links and n_links_mode == "mixed":
                    # n_links is discrete: for every value n in {2..max_links} fix n_links = n AND every inactive
                    # link variable at its canonical value, so the acquisition is optimised over ACTIVE dimensions
                    # only and the scored point is exactly the canonical design that is simulated.
                    fixed = [fixed_features_for(problem, n) for n in range(2, problem.max_links + 1)]
                    cand, _ = optimize_acqf_mixed(a, bounds, q=k, fixed_features_list=fixed,
                                                  num_restarts=num_restarts, raw_samples=raw_samples,
                                                  options={"batch_limit": 5, "maxiter": 200})
                else:
                    cand, _ = optimize_acqf(a, bounds, q=k, num_restarts=num_restarts, raw_samples=raw_samples,
                                            sequential=k > 1, options={"batch_limit": 5, "maxiter": 200})
            return cand.detach().cpu().numpy()

        seen = {x.tobytes() for x in ev.X}
        Ucand, used_pool = None, False
        if consec_dup >= DUP_RETRY_CAP:                 # duplicate cap: take the acquisition's next-best candidates
            Ucand, used_pool = _pool_candidates(a, problem, bounds, k, seen, dev, seed, it), True
            stats["n_dup_cap_pool"] += 1
        else:
            for attempt in range(ACQ_ATTEMPTS):
                try:
                    Ucand = optimise(attempt)
                    break
                except Exception as e:
                    stats["n_acq_fail"] += 1
                    _log_failure(seed, it, f"acq_attempt{attempt}", e, ev.n_sims)
                    _free_gpu()
            if Ucand is None:                           # last resort: next-best candidates of the acquisition
                try:
                    Ucand, used_pool = _pool_candidates(a, problem, bounds, k, seen, dev, seed, it), True
                    stats["n_acq_pool"] += 1
                except Exception as e:
                    _log_failure(seed, it, "acq_pool", e, ev.n_sims)
                    raise RuntimeError("acquisition failed, retries and pool fallback exhausted") from e
        n_before = ev.n_sims
        ev.evaluate(to_x(problem, Ucand))
        consec_dup = consec_dup + 1 if ev.n_sims == n_before else 0
        stats["n_dup_retry"] += int(ev.n_sims == n_before)
    stats["n_random_fallback"] = 0                      # by construction: random designs are never proposed
    return ev.result({**stats, "own_surrogate": botorch_predictor(problem)})


def botorch_ehvi_q1(problem, budget, seed, **kw):
    return botorch_bo(problem, budget, seed, q=1, acq="ehvi", **kw)


def botorch_ehvi_q5(problem, budget, seed, **kw):
    return botorch_bo(problem, budget, seed, q=5, acq="ehvi", **kw)


def botorch_relaxed_q1(problem, budget, seed, **kw):
    """ABLATION (pitfall): the first, flawed handling of n_links. Continuous relaxation, inactive variables free,
    canonicalised only after the proposal, so the scored point differs from the simulated design."""
    return botorch_bo(problem, budget, seed, q=1, acq="ehvi", n_links_mode="relaxed", **kw)


def botorch_nehvi_q1(problem, budget, seed, **kw):
    # the run on easy used the lighter settings 8 / 128 / 64 (see DEVIATIONS.md)
    return botorch_bo(problem, budget, seed, q=1, acq="nehvi", **kw)


def botorch_nehvi_q5(problem, budget, seed, **kw):
    return botorch_bo(problem, budget, seed, q=5, acq="nehvi", **kw)


# -------------------------------------------------------------------- pymoo
def _pymoo_vars(problem):
    from pymoo.core.variable import Integer, Real
    v = {}
    for j in range(problem.n_var):
        if problem.variable_links and j == 0:
            v[f"x{j}"] = Integer(bounds=(2, problem.max_links))
        else:
            v[f"x{j}"] = Real(bounds=(float(problem.xl[j]), float(problem.xu[j])))
    return v


def pymoo_nsga2(problem, budget, seed, pop=20, eta_c=15.0, eta_m=20.0, pm_mult=1.0,
                p_c=0.9, n0=None, sbx_prob_var=0.5, pm_prob=0.9, dedup=True, bound_mode="bounded", **kw):
    """pymoo NSGA-II (RankAndCrowding survival) through the ask/tell interface.
    Mixed variables: n_links is an Integer (rounded SBX / PM), the rest Real.
    The first population is the shared initial design (extended with random
    designs if pop > n0, truncated by survival if pop < n0)."""
    from pymoo.core.mixed import (MixedVariableDuplicateElimination, MixedVariableGA,
                                  MixedVariableMating)
    from pymoo.core.duplicate import NoDuplicateElimination
    from pymoo.core.population import Population
    from pymoo.core.problem import Problem
    from pymoo.core.variable import Integer, Real
    from pymoo.algorithms.moo.nsga2 import RankAndCrowding, binary_tournament
    from pymoo.operators.selection.tournament import TournamentSelection
    from pymoo.operators.crossover.sbx import SBX
    from pymoo.operators.mutation.pm import PM
    from pymoo.operators.repair.rounding import RoundingRepair

    d = problem.n_var
    pvars = _pymoo_vars(problem)
    names = list(pvars)
    to_dict = lambda x: {n: (int(round(x[j])) if problem.variable_links and j == 0 else float(x[j]))  # noqa: E731
                         for j, n in enumerate(names)}
    to_vec = lambda dd: np.array([dd[n] for n in names], float)  # noqa: E731

    class _P(Problem):
        def __init__(self):
            super().__init__(vars=pvars, n_obj=problem.n_obj)

    ev = SimBudget(problem, budget)
    X0 = initial_design(problem, seed, n0)[:budget]
    rng = np.random.default_rng(seed)
    if len(X0) < pop and budget > len(X0):
        extra = to_x(problem, rng.random((min(pop - len(X0), budget - len(X0)), d)))
        X0 = np.vstack([X0, extra])
    pm = min(1.0, pm_mult / d)
    if bound_mode == "clip":
        # ablation: the numpy implementation's operators (unbounded SBX on every variable, PM step, then clip to
        # the bounds) inside pymoo, to test whether bound handling explains the numpy/pymoo gap
        from pymoo.core.crossover import Crossover
        from pymoo.core.mutation import Mutation

        class ClipSBX(Crossover):
            def __init__(self, **k):
                super().__init__(2, 2, prob=p_c, **k)

            def _do(self, problem, X, *a, random_state=None, **k):
                rs = random_state if random_state is not None else np.random.default_rng()
                a_, b_ = X[0].astype(float), X[1].astype(float)
                u = rs.random(a_.shape)
                beta = np.where(u <= 0.5, (2 * u) ** (1 / (eta_c + 1)), (1 / (2 * (1 - u))) ** (1 / (eta_c + 1)))
                swap = rs.random(a_.shape) < 0.5
                c1 = 0.5 * ((1 + beta) * a_ + (1 - beta) * b_)
                c2 = 0.5 * ((1 - beta) * a_ + (1 + beta) * b_)
                out = np.stack([np.where(swap, c2, c1), np.where(swap, c1, c2)])
                return np.clip(out, problem.xl, problem.xu)

        class ClipPM(Mutation):
            def __init__(self, **k):
                super().__init__(prob=1.0, prob_var=pm, **k)

            def _do(self, problem, X, *a, random_state=None, **k):
                rs = random_state if random_state is not None else np.random.default_rng()
                X = X.astype(float)
                u = rs.random(X.shape)
                delta = np.where(u < 0.5, (2 * u) ** (1 / (eta_m + 1)) - 1, 1 - (2 * (1 - u)) ** (1 / (eta_m + 1)))
                m = rs.random(X.shape) < pm
                return np.clip(X + m * delta * (problem.xu - problem.xl), problem.xl, problem.xu)

        xover = {Real: ClipSBX(), Integer: ClipSBX(vtype=float, repair=RoundingRepair())}
        mut = {Real: ClipPM(), Integer: ClipPM(vtype=float, repair=RoundingRepair())}
    else:
        xover = {Real: SBX(prob=p_c, eta=eta_c, prob_var=sbx_prob_var),
                 Integer: SBX(prob=p_c, eta=eta_c, prob_var=sbx_prob_var, vtype=float, repair=RoundingRepair())}
        mut = {Real: PM(eta=eta_m, prob=pm_prob, prob_var=pm),
               Integer: PM(eta=eta_m, prob=pm_prob, prob_var=pm, vtype=float, repair=RoundingRepair())}
    mating = MixedVariableMating(
        selection=TournamentSelection(func_comp=binary_tournament),
        crossover=xover, mutation=mut,
        eliminate_duplicates=(MixedVariableDuplicateElimination() if dedup else NoDuplicateElimination()))
    algo = MixedVariableGA(pop_size=pop, survival=RankAndCrowding(), mating=mating,
                           sampling=Population.new(X=np.array([to_dict(x) for x in X0], dtype=object)),
                           eliminate_duplicates=(MixedVariableDuplicateElimination() if dedup else NoDuplicateElimination()))
    algo.tournament_type = "comp_by_dom_and_crowding"   # as in pymoo NSGA2
    algo.advance_after_initial_infill = True            # rank/crowd the first population, as NSGA2 does
    algo.setup(_P(), termination=("n_gen", 10 ** 9), seed=seed, verbose=False)
    for _ in range(50 * budget):
        infills = algo.ask()
        if ev.remaining <= 0:
            break
        k = min(len(infills), ev.remaining) if ev.n_sims >= len(X0) else len(infills)
        infills = infills[:k]
        X = np.array([to_vec(dd) for dd in infills.get("X")])
        infills.set("F", ev.evaluate(X))
        algo.tell(infills=infills)
        if algo.pop is not None and len(algo.pop) > pop:      # n0 > pop: truncate by survival
            algo.pop = algo.survival.do(algo.problem, algo.pop, n_survive=pop,
                                        random_state=algo.random_state, algorithm=algo)
        if ev.remaining <= 0:
            break
    return ev.result()


def pymoo_default(problem, budget, seed, **kw):
    return pymoo_nsga2(problem, budget, seed, **kw)


LIB_METHODS = {"botorch_ehvi_q1": botorch_ehvi_q1, "botorch_ehvi_q5": botorch_ehvi_q5,
               "botorch_relaxed_q1": botorch_relaxed_q1, "botorch_nehvi_q1": botorch_nehvi_q1, "botorch_nehvi_q5": botorch_nehvi_q5,
               "pymoo_nsga2": pymoo_nsga2}
try:    # 2026-11-30 extra experiment (feasibility-aware BoTorch, spatial); see methods/feas.py and DEVIATIONS.md
    from methods.feas import botorch_nehvi_q1_feas
    LIB_METHODS["botorch_nehvi_q1_feas"] = botorch_nehvi_q1_feas
    from methods.feas import botorch_nehvi_q1_validonly, botorch_nehvi_q1_tr_feas
    LIB_METHODS["botorch_nehvi_q1_tr_feas"] = botorch_nehvi_q1_tr_feas
    LIB_METHODS["botorch_nehvi_q1_validonly"] = botorch_nehvi_q1_validonly
except Exception:   # pragma: no cover
    pass
