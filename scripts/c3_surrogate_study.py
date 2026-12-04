"""C3 surrogate-trust study on MuJoCo easy_mj / medium_mj (GP, deep ensemble of 5 MLPs).  No new simulations except the re-simulation gap.
Data = the saved C1 headline runs (results/raw/main/runs), per test seed s:
  train  : first n_train designs of the C1 `random` run (n_train in {100, 200})       (uniform-ish random designs)
  cal    : 500 FRESH random designs per (regime, seed) from a disjoint seed stream, simulated here (2026-11-24; was 100, then a pool from other seeds' runs)
  test(i): random designs 300-499                      (held-out random designs; in-distribution)
  test(ii): CHOSEN designs = sims n0..499 of each optimiser's own run (the shared initial LHS design, first n0, is excluded; split into early/late halves) (pymoo_tuned, gp_bo, sa_nsga2, botorch_nehvi_q1 where finished):
            optimiser-induced shift.  Their true F is already simulated in C1 (free).
  shift model (weighted conformal): logistic regression on (u, u^2), class-balanced, separating random designs 0-199 (label 0) from that
            optimiser's chosen designs (label 1), 5-fold cross-fitted over the chosen designs; w(x) = p/(1-p) (clipped at the 99th percentile of the cal+test weights).  Weighted split conformal (Tibshirani et al. 2019) on
            standardised scores |err|/sigma, level 90%.
Metrics per objective: nRMSE (scale = range of train F), 90% interval coverage and width (Gaussian from mean/std), AUROC of sigma for the top-20%
errors, Spearman(sigma, |err|), coverage of split conformal and of weighted conformal (+ weight ESS).  Re-simulation gap: NSGA-II on the surrogate
means, 30 randomly chosen predicted-front designs re-simulated: predicted HV vs true HV (ratio) and HV of train+chosen (30 sims per unit).
Resumable (one csv per unit under results/summary/c3/units/).   usage: OMP_NUM_THREADS=1 nice python scripts/c3_surrogate_study.py --workers 4 [--seeds 0,1] [--regimes easy_mj]"""
import argparse, glob, os, sys, time, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from scipy.stats import norm, spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from robot_arm_bench.evaluator import default_n0
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from methods.base import nsga2_on_function, fast_nondominated_sort, to_u, to_x
from robot_arm_bench.protocol import MJ_BOUNDS, PRIMARY_REF, REFS
from robot_arm_bench.surrogates import GP, MLPEnsemble, MultiSurrogate

RUNS = "results/raw/main/runs"; OUT = "results/summary/c3"
OPTS = ["pymoo_tuned", "gp_bo", "sa_nsga2", "botorch_nehvi_q1", "botorch_nehvi_q5"]
ALPHA = 0.10; REF = REFS[PRIMARY_REF]; NCAL = 500; CAL_STREAM = 8_675_309; SEQ_K = 100; SEQ_N = 50


def load(reg, m, s):
    f = f"{RUNS}/{reg}_{m}_s{s}.npz"
    if not (os.path.exists(f) and os.path.exists(f + ".re.json")): return None
    d = np.load(f); return d["X"], d["F"]


def wquantile(scores, w_cal, w_test, alpha=ALPHA):
    """weighted split-conformal quantile of the standardised scores for one test point (mass w_test at +inf)."""
    o = np.argsort(scores); s = scores[o]; p = np.append(w_cal[o], w_test); p = p / p.sum()
    c = np.cumsum(p[:-1]); k = np.searchsorted(c, 1 - alpha)
    return s[k] if k < len(s) else np.inf


def metrics(m, sd, y, scale):
    ae = np.abs(m - y); hw = norm.ppf(1 - ALPHA / 2) * sd
    big = ae >= np.quantile(ae, 0.8)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); sp = spearmanr(sd, ae).statistic
    return dict(nrmse=float(np.sqrt(np.mean(((m - y) / scale) ** 2))), cov90=float(np.mean(ae <= hw)), width90=float(np.mean(2 * hw) / scale),
                auroc=float(roc_auc_score(big, sd)) if 0 < big.sum() < len(big) else np.nan, spearman_sd_err=float(sp),
                med_abs_err=float(np.median(ae)), med_abs_err_frac=float(np.median(ae) / scale), auroc_uninformative=float(np.median(ae) / scale < 0.01))


def cal_pool(reg, s, n0, n=NCAL):
    """FRESH calibration designs: n new uniform-random designs per (regime, seed), simulated here (cached in results/summary/c3/cal/), from a seed stream
    [CAL_STREAM, regime_index, seed] that is disjoint from every training/test/run seed (those are plain integers 0-9, 100-104).  Never the shared initial design."""
    f = f"{OUT}/cal/{reg}_s{s}.npz"
    if os.path.exists(f): d = np.load(f); return d["X"], d["F"]
    p = get_problem(reg); rng = np.random.default_rng([CAL_STREAM, ["easy_mj", "medium_mj"].index(reg), s]); X, F = [], []
    while sum(len(x) for x in X) < n:
        x = to_x(p, rng.random((n, p.n_var))); y = p.evaluate(x); ok = np.isfinite(y).all(1); X.append(x[ok]); F.append(y[ok])
    X, F = np.vstack(X)[:n], np.vstack(F)[:n]; os.makedirs(f"{OUT}/cal", exist_ok=True)
    np.savez(f + ".tmp.npz", X=X, F=F); os.replace(f + ".tmp.npz", f); return X, F


def block(rows, base, p, mt, st, Ft, scale, score_cal, wts):
    """metrics of one test set for one surrogate; wts = None or (wc, wt) (already clipped)."""
    for j, oname in enumerate(p.obj_names):
        r = metrics(mt[:, j], st[:, j], Ft[:, j], scale[j])
        q = np.sort(score_cal[:, j])[min(int(np.ceil((len(score_cal) + 1) * (1 - ALPHA))), len(score_cal)) - 1]
        r["cov90_split_cp"] = float(np.mean(np.abs(mt[:, j] - Ft[:, j]) <= q * st[:, j]))
        if wts is not None:
            wc, wt, extra = wts
            qw = np.array([wquantile(score_cal[:, j], wc, wt[i]) for i in range(len(mt))])
            r["cov90_weighted_cp"] = float(np.mean(np.abs(mt[:, j] - Ft[:, j]) <= qw * st[:, j])); r.update(extra)
        rows.append(dict(**base, objective=oname, **r))


def weights(clf, pr, Ucal):
    pr = np.clip(pr, 1e-3, 1 - 1e-3); wt = pr / (1 - pr)
    pc = np.clip(clf.predict_proba(np.hstack([Ucal, Ucal ** 2]))[:, 1], 1e-3, 1 - 1e-3); wc = pc / (1 - pc)
    clip = float(np.quantile(np.r_[wc, wt], 0.99)); wc, wt = np.minimum(wc, clip), np.minimum(wt, clip)       # clip at the 99th percentile (pre-specified)
    return wc, wt, dict(w_ess_cal=float(wc.sum() ** 2 / (wc ** 2).sum()), w_clip=clip,
                        shift_clf_auc_cal_vs_test=float(roc_auc_score(np.r_[np.zeros(len(pc)), np.ones(len(pr))], np.r_[pc, pr])))


def unit(args):
    reg, s, ntr = args
    out = f"{OUT}/units/{reg}_s{s}_n{ntr}.csv"
    if os.path.exists(out): return out, "skip"
    rnd = load(reg, "random", s)
    if rnd is None or len(rnd[0]) < 500: return out, "no random run"
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    n0 = default_n0(p); Xr, Fr = rnd; Ur = to_u(p, Xr)
    Utr, Ftr = Ur[:ntr], Fr[:ntr]; Xcal, Fcal = cal_pool(reg, s, n0); Ucal = to_u(p, Xcal)
    tests = {"random": (Ur[300:500], Fr[300:500], None)}; shift = {}
    phi = lambda U: np.hstack([U, U ** 2])
    for m in OPTS:
        r = load(reg, m, s)
        if r is None or len(r[0]) < 500: continue
        # CHOSEN designs = everything after the shared initial LHS design (first n0 sims are random, not chosen): sims n0..499
        assert np.allclose(r[0][:n0], rnd[0][:n0]), (reg, m, s, "initial design differs")
        Uo, Fo = to_u(p, r[0])[n0:500], r[1][n0:500]; half = len(Uo) // 2
        # shift model = logistic regression on the design variables (u, u^2), class-balanced, 5-fold cross-fitted over the chosen designs
        pr_all = np.zeros(len(Uo)); folds = np.arange(len(Uo)) % 5
        for k in range(5):
            tr = folds != k
            Xs = np.vstack([Ur[:200], Uo[tr]]); lab = np.r_[np.zeros(200), np.ones(tr.sum())]
            c = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(phi(Xs), lab); pr_all[~tr] = c.predict_proba(phi(Uo[~tr]))[:, 1]
        clf = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(phi(np.vstack([Ur[:200], Uo])), np.r_[np.zeros(200), np.ones(len(Uo))])
        shift[m] = (clf, pr_all, r, n0)
        for part, sl in (("all", slice(0, len(Uo))), ("early", slice(0, half)), ("late", slice(half, len(Uo)))):
            tests[f"{m}|{part}"] = (Uo[sl], Fo[sl], (clf, pr_all[sl]))
    scale = Ftr.max(0) - Ftr.min(0); rows, resim = [], []
    mk = {"GP": lambda: MultiSurrogate(lambda: GP(p.n_var, refit_every=1, seed=s), 3), "DeepEnsemble": lambda: MultiSurrogate(lambda: MLPEnsemble(p.n_var, seed=s), 3)}
    models = {k: f().fit(Utr, Ftr) for k, f in mk.items()}
    for name, sur in models.items():
        mc, sc = sur.predict(Ucal); score_cal = np.abs(mc - Fcal) / sc
        for tname, (Ut, Ft, c) in tests.items():
            mt, st = sur.predict(Ut)
            block(rows, dict(regime=reg, seed=s, n_train=ntr, model=name, test=tname), p, mt, st, Ft, scale, score_cal, None if c is None else weights(c[0], c[1], Ucal))
        # re-simulation gap
        rng = np.random.default_rng([s, ntr, 11]); keep = fast_nondominated_sort(Ftr) == 0
        Uf, Ff, rank = nsga2_on_function(lambda Z: sur.predict(Z)[0], p.n_var, 80, 60, rng, init=Utr[keep])
        Uf, Ff = Uf[rank == 0], Ff[rank == 0]
        if len(Uf) > 30:
            ix = rng.choice(len(Uf), 30, replace=False); Uf, Ff = Uf[ix], Ff[ix]
        Ft_true = p.evaluate(to_x(p, Uf))
        hp_raw = hypervolume(p.normalise(Ff), REF); hp, ht = hypervolume(np.clip(p.normalise(Ff), 0.0, None), REF), hypervolume(p.normalise(Ft_true), REF)   # 2026-11-29: predicted objectives clipped at the ideal point
        resim.append(dict(regime=reg, seed=s, n_train=ntr, model=name, hv_pred=hp, hv_pred_unclipped=hp_raw, hv_true=ht, ratio=ht / max(hp, 1e-12),
                          hv_train=hypervolume(p.normalise(Ftr), REF), hv_train_plus_chosen=hypervolume(p.normalise(np.vstack([Ftr, Ft_true])), REF),
                          front_still_nd=float(nondominated_mask(Ft_true).mean()), n_front=len(Uf)))
    if ntr == 100:      # SEQUENTIAL setting (done once per seed): surrogate trained on a run's own first K designs, tested on its next 50 chosen designs
        for m, (clf, pr_all, r, n0_) in shift.items():
            Us_, Fs_ = to_u(p, r[0]), r[1]; Utr_s, Ftr_s = Us_[:SEQ_K], Fs_[:SEQ_K]; sl = slice(SEQ_K - n0_, SEQ_K + SEQ_N - n0_)
            sc_s = Ftr_s.max(0) - Ftr_s.min(0)
            for name, f in mk.items():
                sur = f().fit(Utr_s, Ftr_s); mc, sc = sur.predict(Ucal); score_cal = np.abs(mc - Fcal) / sc
                mt, st = sur.predict(Us_[SEQ_K:SEQ_K + SEQ_N])
                block(rows, dict(regime=reg, seed=s, n_train=ntr, model=name, test=f"{m}|seq"), p, mt, st, Fs_[SEQ_K:SEQ_K + SEQ_N], sc_s, score_cal,
                      weights(clf, pr_all[sl], Ucal))
    os.makedirs(f"{OUT}/units", exist_ok=True)
    pd.DataFrame(rows).to_csv(out + ".tmp", index=False); pd.DataFrame(resim).to_csv(out.replace(".csv", "_resim.csv"), index=False); os.replace(out + ".tmp", out)
    return out, "done"


def cal_job(a): cal_pool(a[0], a[1], 0); return a


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=2); ap.add_argument("--seeds", default="0,1,2,3,4,5,6,7,8,9")
    ap.add_argument("--regimes", default="easy_mj,medium_mj"); ap.add_argument("--ntrain", default="100,200"); a = ap.parse_args()
    os.makedirs(f"{OUT}/units", exist_ok=True)
    jobs = [(r, int(s), int(n)) for r in a.regimes.split(",") for s in a.seeds.split(",") for n in a.ntrain.split(",")]
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(a.workers) as pool:
        list(pool.imap_unordered(cal_job, sorted({(r, s) for r, s, _ in jobs})))
        for o, st in pool.imap_unordered(unit, jobs): print(st, o, flush=True)
    f = glob.glob(f"{OUT}/units/*_n[0-9]*.csv"); f = [x for x in f if not x.endswith("_resim.csv")]
    pd.concat([pd.read_csv(x) for x in f]).to_csv(f"{OUT}/c3_metrics.csv", index=False)
    pd.concat([pd.read_csv(x) for x in glob.glob(f"{OUT}/units/*_resim.csv")]).to_csv(f"{OUT}/c3_resim.csv", index=False)
