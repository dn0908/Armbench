"""EXTRA EXPERIMENT (2026-11-30, user-approved freeze exception; DEVIATIONS.md): BoTorch qLogNEHVI q=1 with SEPARATE feasibility modelling, for the spatial task
(invalid designs get the fixed PENALTY3 objectives; the headline BoTorch q=1 fits its objective GPs on those penalty values too).
Variant: objective GPs (one SingleTaskGP per objective, standardised) are fit on VALID designs only; a feasibility GP is fit on all designs with latent labels
+1 (valid) / -1 (invalid) (GP regression on labels = a cheap GP-classifier surrogate; P(valid) = P(latent > 0)); the acquisition is qLogNEHVI with the
feasibility GP as a BoTorch outcome constraint (latent > 0), i.e. the expected HV improvement is weighted by the probability that the candidate is valid.
Invalid designs still cost a simulation. Everything else is identical to methods.lib.botorch_bo (cold fits, 10 restarts / 512 raw / 128 MC, same shared
initial design and SimBudget, same duplicate / failure handling and counters)."""
from __future__ import annotations
import warnings
import numpy as np
from robot_arm_bench.evaluator import SimBudget, initial_design
from methods.base import to_u, to_x
from methods.lib import (ACQ_ATTEMPTS, DUP_RETRY_CAP, _dev, _fit_robust, _free_gpu, _log_failure, _pool_candidates, _torch, botorch_predictor,
                          fixed_features_for)
from robot_arm_bench.mujoco.spatial import PENALTY3
from robot_arm_bench.protocol import PRIMARY_REF, REFS


def valid_mask(F):
    return ~np.all(np.isclose(np.asarray(F), PENALTY3[None, :]), axis=1)


def _fit_feasibility(U, valid, dev):
    torch = _torch()
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.mlls import ExactMarginalLogLikelihood
    Ut = torch.as_tensor(U, dtype=torch.float64, device=dev)
    s = torch.as_tensor(np.where(valid, 1.0, -1.0)[:, None], dtype=torch.float64, device=dev)
    m = SingleTaskGP(Ut, s)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    return m


def botorch_nehvi_q1_feas(problem, budget, seed, q=1, n0=None, num_restarts=10, raw_samples=512, mc_samples=128, use_classifier=True, tr=False, tr_len0=0.8, tr_len_min=0.03, tr_succ_tol=3, tr_fail_tol=5, **kw):
    torch = _torch()
    from botorch.acquisition.multi_objective.logei import qLogNoisyExpectedHypervolumeImprovement
    from botorch.acquisition.multi_objective.objective import IdentityMCMultiOutputObjective
    from botorch.models import ModelListGP
    from botorch.optim import optimize_acqf, optimize_acqf_mixed
    from botorch.sampling.normal import SobolQMCNormalSampler
    from torch.distributions import Normal
    dev = _dev(); torch.manual_seed(seed)
    ev = SimBudget(problem, budget)
    ev.evaluate(initial_design(problem, seed, n0)[:budget])
    ref = torch.full((problem.n_obj,), -float(REFS[PRIMARY_REF][0]), dtype=torch.float64, device=dev)
    bounds = torch.stack([torch.zeros(problem.n_var), torch.ones(problem.n_var)]).to(torch.float64).to(dev)
    stats = dict(n_acq_fail=0, n_fit_fail=0, n_fit_recovered=0, n_acq_pool=0, n_dup_cap_pool=0, n_dup_retry=0, n_feas_fit_fail=0, n_no_constraint_iters=0, n_all_data_fallback=0)
    pv_prop = []; consec_dup = 0
    from robot_arm_bench.hv import hypervolume as _hv, nondominated_mask as _nd
    tr_L = tr_len0; tr_succ = tr_fail = 0; tr_rng = np.random.default_rng(seed * 4099 + 17); tr_Ls = []; stats.update(n_tr_restarts=0)
    for it in range(50 * budget):
        if ev.remaining <= 0:
            break
        torch.manual_seed(seed * 100003 + it)
        U = to_u(problem, np.array(ev.X)); F = np.array(ev.F); valid = valid_mask(F)
        if valid.sum() < 5:                                           # too few valid designs for objective GPs: use all (counted)
            valid = np.ones(len(F), bool); stats["n_all_data_fallback"] += 1; feas_possible = False
        else:
            feas_possible = (~valid_mask(F)).any()
        Y = -problem.normalise(F)
        model, jit = _fit_robust(U[valid], Y[valid], dev, stats, seed, it, ev.n_sims)
        con = None
        if feas_possible and use_classifier:
            try:
                con = _fit_feasibility(U, valid_mask(F), dev)
            except Exception as e:
                stats["n_feas_fit_fail"] += 1; _log_failure(seed, it, "feas_fit", e, ev.n_sims); _free_gpu()
        if con is None and use_classifier:
            stats["n_no_constraint_iters"] += 1
        full = ModelListGP(*model.models, con) if con is not None else model
        sampler = SobolQMCNormalSampler(torch.Size([mc_samples]), seed=seed * 7919 + it)
        extra = dict(objective=IdentityMCMultiOutputObjective(outcomes=list(range(problem.n_obj))), constraints=[lambda Z: -Z[..., problem.n_obj]]) if con is not None else {}
        a = qLogNoisyExpectedHypervolumeImprovement(full, ref_point=ref, X_baseline=torch.as_tensor(U[valid], dtype=torch.float64, device=dev),
                                                    sampler=sampler, prune_baseline=True, **extra)
        k = min(q, ev.remaining)
        bnds = bounds
        if tr:                                    # TuRBO-style trust region: box of side tr_L (unit cube) around a random valid non-dominated design
            vm = valid_mask(F); Fv = problem.normalise(F[vm] if vm.any() else F); Uv = U[vm] if vm.any() else U; nd = np.flatnonzero(_nd(Fv))
            cen = Uv[nd[tr_rng.integers(len(nd))]]
            lo = np.clip(cen - tr_L / 2, 0, 1); hi = np.clip(cen + tr_L / 2, 0, 1)
            bnds = torch.stack([torch.as_tensor(lo), torch.as_tensor(hi)]).to(torch.float64).to(dev); tr_Ls.append(tr_L)

        def optimise(attempt):
            torch.manual_seed(seed * 100003 + it * 31 + attempt)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                if problem.variable_links:
                    fixed = [fixed_features_for(problem, n) for n in range(2, problem.max_links + 1)]
                    cand, _ = optimize_acqf_mixed(a, bnds, q=k, fixed_features_list=fixed, num_restarts=num_restarts, raw_samples=raw_samples,
                                                  options={"batch_limit": 5, "maxiter": 200})
                else:
                    cand, _ = optimize_acqf(a, bnds, q=k, num_restarts=num_restarts, raw_samples=raw_samples, sequential=k > 1, options={"batch_limit": 5, "maxiter": 200})
            return cand.detach().cpu().numpy()

        seen = {x.tobytes() for x in ev.X}; Ucand = None
        if consec_dup >= DUP_RETRY_CAP:
            Ucand = _pool_candidates(a, problem, bnds, k, seen, dev, seed, it); stats["n_dup_cap_pool"] += 1
        else:
            for attempt in range(ACQ_ATTEMPTS):
                try:
                    Ucand = optimise(attempt); break
                except Exception as e:
                    stats["n_acq_fail"] += 1; _log_failure(seed, it, f"acq_attempt{attempt}", e, ev.n_sims); _free_gpu()
            if Ucand is None:
                try:
                    Ucand = _pool_candidates(a, problem, bnds, k, seen, dev, seed, it); stats["n_acq_pool"] += 1
                except Exception as e:
                    _log_failure(seed, it, "acq_pool", e, ev.n_sims)
                    raise RuntimeError("acquisition failed, retries and pool fallback exhausted") from e
        if con is not None:                                            # model's P(valid) at the proposal (diagnostic)
            with torch.no_grad():
                post = con.posterior(torch.as_tensor(np.atleast_2d(Ucand), dtype=torch.float64, device=dev), observation_noise=True)
                pv = Normal(0.0, 1.0).cdf(post.mean / post.variance.sqrt()).cpu().numpy().ravel()
            pv_prop.extend(pv.tolist())
        else:
            pv_prop.extend([np.nan] * len(np.atleast_2d(Ucand)))
        n_before = ev.n_sims
        if tr:
            R = np.full(problem.n_obj, float(REFS[PRIMARY_REF][0])); hv0 = _hv(problem.normalise(np.array(ev.F)), R)
        ev.evaluate(to_x(problem, Ucand))
        if tr and ev.n_sims > n_before:
            hv1 = _hv(problem.normalise(np.array(ev.F)), R)
            if hv1 > hv0 + 1e-6: tr_succ += 1; tr_fail = 0
            else: tr_fail += 1; tr_succ = 0
            if tr_succ >= tr_succ_tol: tr_L = min(1.0, tr_L * 2); tr_succ = 0
            elif tr_fail >= tr_fail_tol: tr_L = tr_L / 2; tr_fail = 0
            if tr_L < tr_len_min: tr_L = tr_len0; tr_succ = tr_fail = 0; stats["n_tr_restarts"] += 1
        consec_dup = consec_dup + 1 if ev.n_sims == n_before else 0
        stats["n_dup_retry"] += int(ev.n_sims == n_before)
    stats["n_random_fallback"] = 0
    if tr: stats["tr_length_trace"] = np.array(tr_Ls)
    return ev.result({**stats, "p_valid_at_proposal": np.array(pv_prop), "own_surrogate": botorch_predictor(problem)})


def botorch_nehvi_q1_validonly(problem, budget, seed, **kw):
    """Ablation (2026-11-30): objective GPs on valid designs only, plain qLogNEHVI, NO feasibility classifier / P(valid) weighting."""
    return botorch_nehvi_q1_feas(problem, budget, seed, use_classifier=False, **kw)


def botorch_nehvi_q1_tr_feas(problem, budget, seed, **kw):
    """Option C (2026-12-02): TuRBO-style trust region around qLogNEHVI + feasibility classifier (the MORBO package is not installed; this is the
    single-region TuRBO-style variant, NOT MORBO). Region: box of side L (unit cube) centred on a random valid non-dominated design; L doubles after 3
    consecutive HV-improving proposals, halves after 5 non-improving ones, restarts at 0.8 below 0.03."""
    return botorch_nehvi_q1_feas(problem, budget, seed, use_classifier=True, tr=True, **kw)
