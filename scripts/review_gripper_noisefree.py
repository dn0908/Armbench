"""Follow-up check 1 (CPU only, nice): noise-free scoring of the gripper C1 runs.  For every method, seed 0-9 and budget 50/100/200/500 the run's non-dominated set at that budget
(non-dominated by the stored noisy k=8 F[:budget]) is re-evaluated with k=64 trials (same 64 noise streams for every design, seed RESEED, common random numbers; mass/footprint deterministic).
A noise-free reference front = non-dominated set of ALL re-evaluated designs (all methods, seeds, budgets).  HV (ref 1.1, frozen gripper bounds) of each re-evaluated set, gap to the reference front,
mean +- 95% t-CI, paired exact Wilcoxon vs the tuned GA with Holm over the 5 other methods per budget, mean paired difference +- CI, d_z.
Output results/summary/review/gripper_nf_*.csv.   usage: OMP_NUM_THREADS=1 nice -n 19 python scripts/review_gripper_noisefree.py"""
import os, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS
from robot_arm_bench.mujoco.grasp import evaluate_grasp, gripper_mass_g, FINGER_T
OUT = "results/summary/review"; RESEED = 424242; K = 64; BUD = [50, 100, 200, 500]; METH = ["botorch_nehvi_q1", "botorch_nehvi_q5", "gp_bo", "sa_nsga2", "pymoo_tuned", "random"]
def job(a):
    m, s, i, x = a; return m, s, i, evaluate_grasp(np.asarray(x, float), RESEED, K)[0]
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); n = len(p); adj = np.empty(n); run = 0
    for r, k in enumerate(o): run = max(run, (n - r) * p[k]); adj[k] = min(1, run)
    return adj
if __name__ == "__main__":
    p = get_problem("gripper"); b = MJ_BOUNDS["gripper"]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"]); REF = np.full(3, 1.1)
    data, need = {}, {}
    for m in METH:
        for s in range(10):
            d = np.load(f"results/raw/main/runs/gripper_{m}_s{s}.npz"); X, F = d["X"], d["F"]; data[(m, s)] = (X, F)
            for bb in BUD:
                for i in np.flatnonzero(nondominated_mask(F[:bb])): need[(m, s, int(i))] = X[i]
    print(len(need), "unique (run, design) pairs to re-evaluate at k=64", flush=True)
    with Pool(4) as pool: res = pool.map(job, [(m, s, i, x) for (m, s, i), x in need.items()], chunksize=4)
    fr = {(m, s, i): f for m, s, i, f in res}; pd.DataFrame([dict(method=m, seed=s, idx=i, fail_k64=f) for (m, s, i), f in fr.items()]).to_csv(f"{OUT}/gripper_nf_designs.csv", index=False)
    sets, rows = {}, []
    for (m, s), (X, F) in data.items():
        for bb in BUD:
            nd = np.flatnonzero(nondominated_mask(F[:bb])); Fre = np.array([[fr[(m, s, int(i))], gripper_mass_g(X[i]), 1000.0 * (X[i][3] + 2 * FINGER_T)] for i in nd]); sets[(m, s, bb)] = Fre
            rows.append(dict(method=m, seed=s, budget=bb, n_nd=len(nd), hv_noisy=hypervolume(p.normalise(F[:bb]), REF), hv_nf=hypervolume(p.normalise(Fre), REF)))
    allre = p.normalise(np.vstack(list(sets.values()))); front = allre[nondominated_mask(allre)]; hvref = hypervolume(front, REF)
    D = pd.DataFrame(rows); D["gap_nf"] = 1 - D.hv_nf / hvref; D.to_csv(f"{OUT}/gripper_nf_per_run.csv", index=False)
    print("noise-free reference front", len(front), "designs, HV_ref", hvref, flush=True)
    tci = lambda x: stats.t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x))
    T, P = [], []
    for bb in BUD:
        g = D[D.budget == bb]; ref = g[g.method == "pymoo_tuned"].set_index("seed").gap_nf; fam = []
        for m in METH:
            x = g[g.method == m].set_index("seed").gap_nf; T.append(dict(regime="gripper", method=m, budget=bb, n_seeds=len(x), gap_mean=x.mean(), gap_ci95=tci(x.values), hv_ref=hvref, hv_mean=g[g.method == m].hv_nf.mean(), n_nd=g[g.method == m].n_nd.mean()))
            if m == "pymoo_tuned": continue
            d = (x.loc[ref.index] - ref).values; fam.append(dict(regime="gripper", budget=bb, method=m, reference="pymoo_tuned", n_pairs=len(d), mean_diff_gap=d.mean(), diff_ci95=tci(d), d_z=d.mean() / d.std(ddof=1) if d.std(ddof=1) > 0 else np.nan,
                                                                  frac_better=float(np.mean(d < 0)), p_wilcoxon=stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0))
        for f_, a in zip(fam, holm([f["p_wilcoxon"] for f in fam])): f_["p_holm"] = a
        P += fam
    pd.DataFrame(T).to_csv(f"{OUT}/gripper_nf_gap_table.csv", index=False); pd.DataFrame(P).to_csv(f"{OUT}/gripper_nf_pairwise.csv", index=False)
    pd.set_option("display.width", 250); print(pd.DataFrame(T).round(4).to_string(index=False)); print(pd.DataFrame(P).round(4).to_string(index=False))
