"""Review check 6 (CPU, no optimisation): is gripper HV computed on noisy (k=8) evaluations?  YES: runs store the k=8 noisy F, HV/gaps use it as is.
Here every method's final non-dominated set at 500 sims (non-dominated by the stored noisy F), seeds 0-9, is RE-EVALUATED with k=64 trials (same 64 noise streams for every design:
seed RESEED, so common random numbers across methods; fail_rate re-measured, mass/footprint are deterministic).  HV (ref 1.1, frozen gripper bounds) of the re-evaluated set is compared
with the headline noisy HV@500, ranking and paired Wilcoxon vs tuned GA.  Output results/summary/review/gripper_k64_*.csv.   usage: OMP_NUM_THREADS=1 nice python scripts/review_gripper_noise.py"""
import glob, os, re, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS
from robot_arm_bench.mujoco.grasp import evaluate_grasp, gripper_mass_g, FINGER_T
OUT = "results/summary/review"; RESEED = 424242; K = 64; METH = ["botorch_nehvi_q1", "botorch_nehvi_q5", "gp_bo", "sa_nsga2", "pymoo_tuned", "random"]
def job(a):
    m, s, i, x = a; fail, _ = evaluate_grasp(np.asarray(x, float), RESEED, K); return m, s, i, fail
if __name__ == "__main__":
    p = get_problem("gripper"); b = MJ_BOUNDS["gripper"]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"]); REF = np.full(3, 1.1)
    jobs, meta = [], {}
    for m in METH:
        for s in range(10):
            f = f"results/raw/main/runs/gripper_{m}_s{s}.npz"; d = np.load(f); X, F = d["X"][:500], d["F"][:500]; nd = np.flatnonzero(nondominated_mask(F)); meta[(m, s)] = (F, nd, X)
            jobs += [(m, s, int(i), X[i]) for i in nd]
    print(len(jobs), "designs to re-evaluate (k=64)", flush=True)
    with Pool(6) as pool: res = pool.map(job, jobs, chunksize=4)
    fr = {(m, s, i): fail for m, s, i, fail in res}; rows, sets = [], {}
    for (m, s), (F, nd, X) in meta.items():
        Fre = np.array([[fr[(m, s, int(i))], gripper_mass_g(X[i]), 1000.0 * (X[i][3] + 2 * FINGER_T)] for i in nd]); sets[(m, s)] = Fre
        rows.append(dict(method=m, seed=s, n_nd=len(nd), hv_noisy_k8_500=hypervolume(p.normalise(F), REF), hv_nd_only_noisy=hypervolume(p.normalise(F[nd]), REF), hv_reeval_k64=hypervolume(p.normalise(Fre), REF),
                         mean_fail_noisy=F[nd, 0].mean(), mean_fail_k64=Fre[:, 0].mean()))
    D = pd.DataFrame(rows); allre = np.vstack(list(sets.values())); nn = p.normalise(allre); front = nn[nondominated_mask(nn)]; hvr = hypervolume(front, REF)
    D["gap_reeval_vs_reeval_union"] = 1 - D.hv_reeval_k64 / hvr; D.to_csv(f"{OUT}/gripper_k64_per_run.csv", index=False)
    tci = lambda x: stats.t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x))
    S = []
    for m in METH:
        g = D[D.method == m]; ref = D[D.method == "pymoo_tuned"].set_index("seed"); x = g.set_index("seed")
        r = dict(method=m, n=len(g), n_nd_mean=g.n_nd.mean())
        for c in ("hv_noisy_k8_500", "hv_nd_only_noisy", "hv_reeval_k64", "mean_fail_noisy", "mean_fail_k64"): r[c] = g[c].mean(); r[c + "_ci95"] = tci(g[c].values)
        if m != "pymoo_tuned":
            for c in ("hv_noisy_k8_500", "hv_reeval_k64"):
                d = (x[c] - ref[c]).values; r[f"{c}_diff_vs_ga"] = d.mean(); r[f"{c}_wilcoxon_p"] = stats.wilcoxon(d).pvalue
        S.append(r)
    S = pd.DataFrame(S); S["rank_noisy"] = S.hv_noisy_k8_500.rank(ascending=False); S["rank_reeval"] = S.hv_reeval_k64.rank(ascending=False)
    S.to_csv(f"{OUT}/gripper_k64_summary.csv", index=False); pd.set_option("display.width", 250); print(S.round(4).T.to_string()); print("union re-eval front size", len(front), "HV", hvr)
