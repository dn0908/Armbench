"""Review check 7 (CPU, read-only): the C3 coverage numbers in results/summary/c3 are MARGINAL per objective (cov90 = share of designs whose true objective j lies inside the 90% interval for objective j).
This script re-fits the same surrogates exactly as scripts/c3_surrogate_study.py (same train/cal/test sets, same shift model and weights; imports its functions, no change to it) and also computes JOINT coverage:
share of optimiser-chosen designs (sims n0..499, 'all' split) for which ALL THREE true objectives lie inside their own 90% intervals.  Intervals: Gaussian (mean +- 1.645 sd; GP posterior sd / ensemble spread),
split conformal (q * sd), weighted split conformal (q_w(x) * sd).  Marginal coverage is recomputed alongside and cross-checked against results/summary/c3/units.  Output results/summary/review/c3_joint_coverage*.csv
usage: OMP_NUM_THREADS=1 nice python scripts/review_c3_joint.py"""
import os, sys, numpy as np, pandas as pd
from multiprocessing import get_context
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.dirname(__file__))
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
import c3_surrogate_study as C
from robot_arm_bench.evaluator import default_n0
from robot_arm_bench.instances import get_problem
from methods.base import to_u
from robot_arm_bench.protocol import MJ_BOUNDS
from robot_arm_bench.surrogates import GP, MLPEnsemble, MultiSurrogate
OUT = "results/summary/review"
def job(a):
    reg, s, ntr = a; rnd = C.load(reg, "random", s); p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    n0 = default_n0(p); Xr, Fr = rnd; Ur = to_u(p, Xr); Utr, Ftr = Ur[:ntr], Fr[:ntr]; Xcal, Fcal = C.cal_pool(reg, s, n0); Ucal = to_u(p, Xcal); phi = lambda U: np.hstack([U, U ** 2]); rows = []
    mk = {"GP": lambda: MultiSurrogate(lambda: GP(p.n_var, refit_every=1, seed=s), 3), "DeepEnsemble": lambda: MultiSurrogate(lambda: MLPEnsemble(p.n_var, seed=s), 3)}
    models = {k: f().fit(Utr, Ftr) for k, f in mk.items()}
    for m in C.OPTS:
        r = C.load(reg, m, s)
        if r is None or len(r[0]) < 500: continue
        Uo, Fo = to_u(p, r[0])[n0:500], r[1][n0:500]; pr_all = np.zeros(len(Uo)); folds = np.arange(len(Uo)) % 5
        for k in range(5):
            tr = folds != k; Xs = np.vstack([Ur[:200], Uo[tr]]); lab = np.r_[np.zeros(200), np.ones(tr.sum())]
            c = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(phi(Xs), lab); pr_all[~tr] = c.predict_proba(phi(Uo[~tr]))[:, 1]
        clf = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced").fit(phi(np.vstack([Ur[:200], Uo])), np.r_[np.zeros(200), np.ones(len(Uo))])
        wc, wt, _ = C.weights(clf, pr_all, Ucal)
        for name, sur in models.items():
            mc, sc = sur.predict(Ucal); score_cal = np.abs(mc - Fcal) / sc; mt, st = sur.predict(Uo); ae = np.abs(mt - Fo); n = len(score_cal)
            q = np.array([np.sort(score_cal[:, j])[min(int(np.ceil((n + 1) * (1 - C.ALPHA))), n) - 1] for j in range(3)])
            qw = np.array([[C.wquantile(score_cal[:, j], wc, wt[i]) for j in range(3)] for i in range(len(mt))])
            for kind, hw in (("gaussian", norm.ppf(1 - C.ALPHA / 2) * st), ("split_conformal", q[None, :] * st), ("weighted_conformal", qw * st)):
                ins = ae <= hw; rows.append(dict(regime=reg, seed=s, n_train=ntr, model=name, optimiser=m, interval=kind, n_test=len(mt), joint=float(ins.all(1).mean()), marg_mean=float(ins.mean()),
                                                 marg_reach=float(ins[:, 0].mean()), marg_torque=float(ins[:, 1].mean()), marg_sag=float(ins[:, 2].mean()), n_infinite=int(np.isinf(hw).any(1).sum())))
    return rows
if __name__ == "__main__":
    jobs = [(r, s, n) for r in ("easy_mj", "medium_mj") for s in range(10) for n in (100, 200)]
    with get_context("spawn").Pool(6) as pool: res = pool.map(job, jobs, chunksize=1)
    D = pd.DataFrame([x for r in res for x in r]); D.to_csv(f"{OUT}/c3_joint_coverage_per_unit.csv", index=False)
    S = D.groupby(["regime", "n_train", "model", "interval", "optimiser"])[["joint", "marg_mean", "marg_reach", "marg_torque", "marg_sag"]].mean().reset_index(); S.to_csv(f"{OUT}/c3_joint_coverage.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 500); print(S.round(3).to_string(index=False))
    # cross-check of marginal numbers against the saved units
    M = pd.read_csv("results/summary/c3/c3_metrics.csv"); M = M[M.test.str.endswith("|all")].copy(); M["optimiser"] = M.test.str.split("|").str[0]
    for kind, col in (("gaussian", "cov90"), ("split_conformal", "cov90_split_cp"), ("weighted_conformal", "cov90_weighted_cp")):
        a = M.groupby(["regime", "seed", "n_train", "model", "optimiser"])[col].mean().reset_index().merge(D[D.interval == kind], on=["regime", "seed", "n_train", "model", "optimiser"])
        print("cross-check marginal", kind, "max |diff| =", float((a[col] - a.marg_mean).abs().max()), "over", len(a), "units")
