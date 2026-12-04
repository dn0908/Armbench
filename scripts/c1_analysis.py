"""C1 regime map from the RAW headline runs (results/raw/main/runs/<regime>_<method>_s<seed>.npz, seeds 0-9; frozen MJ_BOUNDS; ref 1.1).
HV gap = 1 - HV(run@b)/HV(reference front); reference front = non-dominated set of the UNION of every evaluated design of every method/seed/budget on the
headline instance (REBUILT 2026-11-29 from the final headline runs only: 6 methods x 10 seeds x all budgets per task; timing, instance and LLM runs excluded; see DEVIATIONS.md).  Budgets 50/100/200/500, mean and 95% t-CI over seeds.
Paired tests (same seed = same initial design): each method vs the tuned GA (pymoo_tuned) and vs random; Wilcoxon signed-rank (two-sided, exact), effect sizes
(mean paired gap difference, paired d_z), Holm correction inside each (regime, budget, reference) family.  Negative difference = method better (lower gap).
Outputs results/summary/{c1_gap_table.csv,c1_pairwise.csv,c1_summary.md,fig_c1_regime_map.png}.   usage: nice python scripts/c1_analysis.py"""
import glob, os, re, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS, PRIMARY_REF, REFS
REF = REFS[PRIMARY_REF]; BUD = [50, 100, 200, 500]; RUNS = "results/raw/main/runs"; OUT = "results/summary"; os.makedirs(OUT, exist_ok=True)
REG = ["easy_mj", "medium_mj", "spatial", "gripper"]
NAME = {"botorch_nehvi_q1": "BoTorch qLogNEHVI q=1", "botorch_nehvi_q5": "BoTorch qLogNEHVI q=5", "gp_bo": "GP-BO (numpy)", "sa_nsga2": "SA-NSGA-II", "pymoo_tuned": "tuned GA (pymoo)", "random": "random"}
COL = {"botorch_nehvi_q1": "#1b9e77", "botorch_nehvi_q5": "#66a61e", "gp_bo": "#7570b3", "sa_nsga2": "#e7298a", "pymoo_tuned": "#d95f02", "random": "#666666"}
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for i, k in enumerate(o): run = max(run, (m - i) * p[k]); adj[k] = min(1, run)
    return adj
rows, pair = [], []
for reg in REG:
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    runs = {}
    for f in glob.glob(f"{RUNS}/{reg}_*_s[0-9].npz"):
        m = re.match(rf"{reg}_(.+)_s(\d)\.npz$", os.path.basename(f))
        if m and os.path.exists(f + ".re.json"): runs.setdefault(m.group(1), {})[int(m.group(2))] = p.normalise(np.load(f)["F"])
    allF = np.vstack([F for d in runs.values() for F in d.values()]); allF = allF[np.isfinite(allF).all(1)]
    front = allF[nondominated_mask(allF)]; hv_ref = hypervolume(front, REF)
    print(reg, "methods", sorted(runs), "union front", len(front), "HV_ref %.4f" % hv_ref, flush=True)
    G = {m: {s: [1 - hypervolume(F[:bb], REF) / hv_ref for bb in BUD] for s, F in d.items()} for m, d in runs.items()}
    for m, d in G.items():
        A = np.array(list(d.values()))
        for i, bb in enumerate(BUD):
            x = A[:, i]; n = len(x); ci = stats.t.ppf(.975, n - 1) * x.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
            rows.append(dict(regime=reg, method=m, budget=bb, n_seeds=n, gap_mean=x.mean(), gap_ci95=ci, hv_ref=hv_ref))
    for ref in ("pymoo_tuned", "random"):
        for i, bb in enumerate(BUD):
            fam = []
            for m in G:
                if m == ref or m not in ("botorch_nehvi_q1", "botorch_nehvi_q5", "gp_bo", "sa_nsga2", "pymoo_tuned", "random"): continue
                ss = sorted(set(G[m]) & set(G[ref]))
                if len(ss) < 5: continue
                d = np.array([G[m][s][i] - G[ref][s][i] for s in ss])
                pw = stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0
                fam.append(dict(regime=reg, budget=bb, method=m, reference=ref, n_pairs=len(ss), mean_diff_gap=d.mean(), d_z=d.mean() / d.std(ddof=1) if d.std(ddof=1) > 0 else np.nan,
                                frac_better=float(np.mean(d < 0)), p_wilcoxon=pw))
            if fam:
                for r_, a in zip(fam, holm([f["p_wilcoxon"] for f in fam])): r_["p_holm"] = a
                pair += fam
T = pd.DataFrame(rows); T.to_csv(f"{OUT}/c1_gap_table.csv", index=False); P = pd.DataFrame(pair); P.to_csv(f"{OUT}/c1_pairwise.csv", index=False)
fig, ax = plt.subplots(1, 4, figsize=(17, 4.2), sharey=False)
for a, reg in zip(ax, REG):
    for m in COL:
        g = T[(T.regime == reg) & (T.method == m)].sort_values("budget")
        if len(g): a.errorbar(g.budget, g.gap_mean, yerr=g.gap_ci95.fillna(0), color=COL[m], marker="o", ms=4, capsize=2, lw=1.4, label=f"{NAME[m]}" + (f" (n={g.n_seeds.iloc[0]})" if g.n_seeds.iloc[0] < 10 else ""))
    a.set_xscale("log"); a.set_yscale("log"); a.set_xticks(BUD); a.set_xticklabels(BUD); a.set_title(reg); a.set_xlabel("true simulations"); a.grid(alpha=.3)
ax[0].set_ylabel("HV gap to union reference front\nmean ± 95% t-CI over seeds"); ax[0].legend(fontsize=7)
fig.suptitle("C1 regime map on MuJoCo: HV gap vs simulations (headline instance, 10 seeds)", fontsize=10); fig.tight_layout(rect=(0, 0, 1, .95))
fig.savefig(f"{OUT}/fig_c1_regime_map.png", dpi=150)
md = ["# C1 regime map (final headline data, 10 seeds per cell; reference front = union of the final headline runs, rebuilt 2026-11-29)\n", "HV gap, mean ± 95% CI (n seeds):\n"]
for reg in REG:
    md += [f"\n## {reg}\n", "| method | " + " | ".join(f"gap@{b}" for b in BUD) + " | n |", "|---|" + "---|" * 5]
    for m in COL:
        g = T[(T.regime == reg) & (T.method == m)].sort_values("budget")
        if len(g): md.append(f"| {NAME[m]} | " + " | ".join(f"{r.gap_mean:.3f} ± {r.gap_ci95:.3f}" for r in g.itertuples()) + f" | {g.n_seeds.iloc[0]} |")
md += ["\n## Paired tests vs tuned GA (Wilcoxon, Holm within regime × budget; diff<0 = method better; d_z paired effect size)\n", "| regime | budget | method | n | Δgap | d_z | share better | p | p Holm |", "|---|---|---|---|---|---|---|---|---|"]
for r in P[P.reference == "pymoo_tuned"].itertuples(): md.append(f"| {r.regime} | {r.budget} | {NAME[r.method]} | {r.n_pairs} | {r.mean_diff_gap:+.3f} | {r.d_z:+.2f} | {r.frac_better:.1f} | {r.p_wilcoxon:.3f} | {r.p_holm:.3f}{' *' if r.p_holm < .05 else ''} |")
open(f"{OUT}/c1_summary.md", "w").write("\n".join(md) + "\n"); print("\n".join(md[:60]))
