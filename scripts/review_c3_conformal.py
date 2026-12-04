"""Follow-up check 3 (CPU, nice): weighted-conformal intervals on optimiser-chosen designs, per task x optimiser x model (same refit as review_c3_joint.py / c3_surrogate_study.py, no change to them):
share of UNBOUNDED intervals (weighted quantile = +inf), median FINITE interval width (raw units and as a share of the training range of that objective) for split vs weighted conformal per objective,
and coverage that counts unbounded intervals as NOT covered (the study's cov90_weighted_cp counts them as covered).   usage: OMP_NUM_THREADS=1 nice -n 19 python scripts/review_c3_conformal.py"""
import os, sys, numpy as np, pandas as pd
from multiprocessing import get_context
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.dirname(__file__))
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
    n0 = default_n0(p); Xr, Fr = rnd; Ur = to_u(p, Xr); Utr, Ftr = Ur[:ntr], Fr[:ntr]; scale = Ftr.max(0) - Ftr.min(0); Xcal, Fcal = C.cal_pool(reg, s, n0); Ucal = to_u(p, Xcal); phi = lambda U: np.hstack([U, U ** 2]); rows = []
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
            qw = np.array([[C.wquantile(score_cal[:, j], wc, wt[i]) for j in range(3)] for i in range(len(mt))]); hs, hw = 2 * q[None, :] * st, 2 * qw * st
            fin = np.isfinite(hw); cov_in = ae <= hw / 2; cov_out = cov_in & fin
            for j, on in enumerate(p.obj_names):
                rows.append(dict(regime=reg, seed=s, n_train=ntr, model=name, optimiser=m, objective=on, n_test=len(mt), share_unbounded=float((~fin[:, j]).mean()),
                                 med_width_split=float(np.median(hs[:, j])), med_width_weighted_finite=float(np.median(hw[fin[:, j], j])) if fin[:, j].any() else np.nan, scale=float(scale[j]),
                                 cov_split=float((ae[:, j] <= hs[:, j] / 2).mean()), cov_weighted_unbounded_covered=float(cov_in[:, j].mean()), cov_weighted_unbounded_not_covered=float(cov_out[:, j].mean())))
            rows.append(dict(regime=reg, seed=s, n_train=ntr, model=name, optimiser=m, objective="JOINT(all 3)", n_test=len(mt), share_unbounded=float((~fin).any(1).mean()), cov_weighted_unbounded_covered=float(cov_in.all(1).mean()),
                             cov_weighted_unbounded_not_covered=float(cov_out.all(1).mean()), cov_split=float((ae <= hs / 2).all(1).mean())))
    return rows
if __name__ == "__main__":
    jobs = [(r, s, n) for r in ("easy_mj", "medium_mj") for s in range(10) for n in (100, 200)]
    with get_context("spawn").Pool(3) as pool: res = pool.map(job, jobs, chunksize=1)
    D = pd.DataFrame([x for r in res for x in r]); D["w_split_rel"] = D.med_width_split / D.scale; D["w_weighted_rel"] = D.med_width_weighted_finite / D.scale; D.to_csv(f"{OUT}/c3_conformal_per_unit.csv", index=False)
    S = D.groupby(["regime", "n_train", "model", "optimiser", "objective"]).agg(share_unbounded=("share_unbounded", "mean"), med_width_split=("med_width_split", "median"), med_width_weighted_finite=("med_width_weighted_finite", "median"),
        w_split_rel=("w_split_rel", "median"), w_weighted_rel=("w_weighted_rel", "median"), cov_split=("cov_split", "mean"), cov_wtd_inf_covered=("cov_weighted_unbounded_covered", "mean"), cov_wtd_inf_not_covered=("cov_weighted_unbounded_not_covered", "mean")).reset_index()
    S.to_csv(f"{OUT}/c3_conformal_summary.csv", index=False); print(S[S.n_train == 200].round(3).to_string(index=False))
