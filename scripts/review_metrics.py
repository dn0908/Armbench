"""Review checks 3 and 4 (read-only, CPU): raw HV table, ranking flags, metric robustness (IGD+, HV gap at reference point 1.2).
Same raw runs, same normalisation, same union reference front as scripts/c1_analysis.py (6 headline methods x 10 seeds, runs with .re.json only).
Writes results/summary/review/{per_run_metrics.csv,raw_hv_table.csv,winners_by_metric.csv,holm_by_metric.csv,changed_cells.csv}.  usage: nice python scripts/review_metrics.py"""
import glob, os, re, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS
RUNS = "results/raw/main/runs"; OUT = "results/summary/review"; BUD = [50, 100, 200, 500]; REG = ["easy_mj", "medium_mj", "spatial", "gripper"]
REFV = {"1.0": 1.0, "1.1": 1.1, "1.2": 1.2, "1.5": 1.5}; METH = ["botorch_nehvi_q1", "botorch_nehvi_q5", "gp_bo", "sa_nsga2", "pymoo_tuned", "random"]
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for i, k in enumerate(o): run = max(run, (m - i) * p[k]); adj[k] = min(1, run)
    return adj
def igd_plus(Fn, front, chunk=2000):
    d = np.empty(len(front))
    for a in range(0, len(front), chunk):
        z = front[a:a + chunk]; d[a:a + chunk] = np.sqrt((np.maximum(Fn[None] - z[:, None], 0.0) ** 2).sum(2)).min(1)
    return float(d.mean())
rows = []; ref_info = {}
for reg in REG:
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"]); runs = {}
    for f in glob.glob(f"{RUNS}/{reg}_*_s[0-9].npz"):
        m = re.match(rf"{reg}_(.+)_s(\d)\.npz$", os.path.basename(f))
        if m and m.group(1) in METH and os.path.exists(f + ".re.json"): runs.setdefault(m.group(1), {})[int(m.group(2))] = p.normalise(np.load(f)["F"])
    allF = np.vstack([F for d in runs.values() for F in d.values()]); allF = allF[np.isfinite(allF).all(1)]; front = allF[nondominated_mask(allF)]
    ref_info[reg] = {k: hypervolume(front, np.full(3, v)) for k, v in REFV.items()}; ref_info[reg]["front_size"] = len(front); print(reg, ref_info[reg], flush=True)
    for m, d in runs.items():
        for s, F in d.items():
            for bb in BUD:
                r = dict(regime=reg, method=m, seed=s, budget=bb, n_runs_method=len(d))
                for k, v in REFV.items(): r[f"hv{k}"] = hypervolume(F[:bb], np.full(3, v)); r[f"gap{k}"] = 1 - r[f"hv{k}"] / ref_info[reg][k]
                r["igd_plus"] = igd_plus(F[:bb], front); rows.append(r)
D = pd.DataFrame(rows); D.to_csv(f"{OUT}/per_run_metrics.csv", index=False)
tci = lambda x: stats.t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
# ---- item 3: raw HV table + ranking flags
T = []
for (reg, bb), g in D.groupby(["regime", "budget"]):
    agg = {m: h for m, h in g.groupby("method")}
    for m, h in agg.items(): T.append(dict(regime=reg, budget=bb, method=m, n=len(h), hv_mean=h.hv1_1.mean() if False else h["hv1.1"].mean(), hv_ci95=tci(h["hv1.1"].values), gap_mean=h["gap1.1"].mean(), gap_ci95=tci(h["gap1.1"].values),
                                          **{f"hv{k}_mean": h[f"hv{k}"].mean() for k in ("1.0", "1.2", "1.5")}, igd_mean=h.igd_plus.mean()))
T = pd.DataFrame(T)
fl = []
for (reg, bb), g in T.groupby(["regime", "budget"]):
    r_hv = g.set_index("method")["hv_mean"].rank(ascending=False); r_gap = g.set_index("method")["gap_mean"].rank(ascending=True)
    alt = {k: g.set_index("method")[c].rank(ascending=(k == "igd")) for k, c in (("hv1.0", "hv1.0_mean"), ("hv1.2", "hv1.2_mean"), ("hv1.5", "hv1.5_mean"))}
    alt["igd"] = g.set_index("method")["igd_mean"].rank(ascending=True)
    fl.append(dict(regime=reg, budget=bb, hv_vs_gap_rank_differs=bool((r_hv != r_gap).any()), **{f"{k}_rank_differs_from_hv1.1": bool((v != r_hv).any()) for k, v in alt.items()}))
FL = pd.DataFrame(fl); T = T.merge(FL, on=["regime", "budget"]); T.to_csv(f"{OUT}/raw_hv_table.csv", index=False)
# ---- item 4: winners and Holm pattern per metric
metrics = {"gap1.1 (baseline)": "gap1.1", "IGD+": "igd_plus", "gap at ref 1.2": "gap1.2"}
W, H = [], []
for mname, col in metrics.items():
    for (reg, bb), g in D.groupby(["regime", "budget"]):
        mean = g.groupby("method")[col].mean(); win = mean.idxmin(); W.append(dict(metric=mname, regime=reg, budget=bb, winner=win, winner_value=mean.min(), runner_up=mean.drop(win).idxmin(), ranking=" > ".join(mean.sort_values().index)))
        ref = g[g.method == "pymoo_tuned"].set_index("seed")[col]; fam = []
        for m in METH:
            if m == "pymoo_tuned": continue
            x = g[g.method == m].set_index("seed")[col]; ss = sorted(set(x.index) & set(ref.index)); d = (x.loc[ss] - ref.loc[ss]).values
            fam.append(dict(metric=mname, regime=reg, budget=bb, method=m, n=len(ss), mean_diff=d.mean(), p=stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0))
        for f_, a in zip(fam, holm([f["p"] for f in fam])): f_["p_holm"] = a; f_["verdict"] = ("better" if f_["mean_diff"] < 0 else "worse") if a < .05 else "ns"
        H += fam
W = pd.DataFrame(W); H = pd.DataFrame(H); W.to_csv(f"{OUT}/winners_by_metric.csv", index=False); H.to_csv(f"{OUT}/holm_by_metric.csv", index=False)
ch = []
for mname in ("IGD+", "gap at ref 1.2"):
    for (reg, bb), g in W[W.metric.isin(["gap1.1 (baseline)", mname])].groupby(["regime", "budget"]):
        a = g[g.metric == "gap1.1 (baseline)"].iloc[0]; b_ = g[g.metric == mname].iloc[0]
        ha = H[(H.metric == "gap1.1 (baseline)") & (H.regime == reg) & (H.budget == bb)].set_index("method").verdict; hb = H[(H.metric == mname) & (H.regime == reg) & (H.budget == bb)].set_index("method").verdict
        diffm = [f"{m}: {ha[m]}->{hb[m]}" for m in ha.index if ha[m] != hb[m]]
        ch.append(dict(metric=mname, regime=reg, budget=bb, winner_baseline=a.winner, winner_alt=b_.winner, winner_changed=a.winner != b_.winner, ranking_baseline=a.ranking, ranking_alt=b_.ranking, ranking_changed=a.ranking != b_.ranking, holm_changes="; ".join(diffm)))
pd.DataFrame(ch).to_csv(f"{OUT}/changed_cells.csv", index=False); print("done")
