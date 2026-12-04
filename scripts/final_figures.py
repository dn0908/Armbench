"""Report figures at print size (7.0 in wide, 8 pt text). blue = model-based, grey = baselines, red = missed/worse.
fig_regime_map (from results/summary/c1_gap_table.csv, c1_pairwise.csv), fig_wallclock (ISOLATED timing runs only: results/raw/timing for easy_mj,
results/summary/slow_validation/A_slow_isolated for gripper_slow), fig_c3_final (results/summary/c3/c3_metrics.csv, n_train=200), fig_warmstart (results/raw/llm_warmstart*, LHS control = C1 seeds 0-2).
usage: python scripts/final_figures.py [regime_map wallclock c3 warmstart]"""
import glob, os, re, sys, textwrap, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
REF = REFS[PRIMARY_REF]; A = "results/summary"; FIG = f"{A}/figs"; os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "figure.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
BLUE, RED, GREY = "#1f5fa8", "#c0392b", "#7f7f7f"
STY = {"botorch_nehvi_q1": ("BoTorch q=1", "#0b3d91", "-"), "botorch_nehvi_q5": ("BoTorch q=5", "#4f8fd8", "-"), "gp_bo": ("GP-BO", "#2e86c1", "--"),
       "sa_nsga2": ("SA-NSGA-II", "#5dade2", "-."), "pymoo_tuned": ("tuned GA", "#4d4d4d", "-"), "random": ("random", "#b0b0b0", "-"), "pymoo_p20": ("GA (pop 20)", "#4d4d4d", "-")}
MB = ["botorch_nehvi_q1", "botorch_nehvi_q5", "gp_bo", "sa_nsga2"]
TASKS = ["easy_mj", "medium_mj", "spatial", "gripper"]; TLAB = {"easy_mj": "easy (5 var)", "medium_mj": "medium (12)", "spatial": "spatial (22)", "gripper": "gripper (noisy)"}
def sup(fig, t): fig.suptitle(textwrap.fill(t, 92), fontsize=8, weight="bold", x=.01, ha="left", y=.995, va="top")
want = sys.argv[1:] or ["regime_map", "wallclock", "c3", "warmstart"]
tci = lambda x: (np.mean(x), stats.t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x)))
def hvcurve(p, F, step):
    ks = list(range(step, len(F) + 1, step)); return np.array(ks), np.array([hypervolume(p.normalise(F[:k]), REF) for k in ks])
def prob(reg, bounds=None):
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"]); return p

if "regime_map" in want:
    G = pd.read_csv(f"{A}/c1_gap_table.csv"); P = pd.read_csv(f"{A}/c1_pairwise.csv"); P = P[P.reference == "pymoo_tuned"]; BUD = [50, 100, 200, 500]
    NF = os.environ.get("GRIPPER_NF", "1") == "1" and os.path.exists(f"{A}/review/gripper_nf_gap_table.csv")      # 2026-12-02: gripper row from k=64 re-evaluated (noise-free) scores
    if NF:
        G = pd.concat([G[G.regime != "gripper"], pd.read_csv(f"{A}/review/gripper_nf_gap_table.csv")[["regime", "method", "budget", "gap_mean"]]], ignore_index=True)
        P = pd.concat([P[P.regime != "gripper"], pd.read_csv(f"{A}/review/gripper_nf_pairwise.csv")[["regime", "budget", "method", "p_holm", "mean_diff_gap"]]], ignore_index=True)
    fig, ax = plt.subplots(figsize=(7.0, 5.1)); ax.set_xlim(0, 4); ax.set_ylim(0, 4); ax.invert_yaxis()
    nwin = 0
    for i, t in enumerate(TASKS):
        for j, b in enumerate(BUD):
            g = G[(G.regime == t) & (G.budget == b)].set_index("method").gap_mean; best = g.idxmin(); ga = g["pymoo_tuned"]
            if best in MB:
                pr = P[(P.regime == t) & (P.budget == b) & (P.method == best)]; sig = len(pr) and pr.p_holm.iloc[0] < .05
                fc = "#9ec5ee" if sig else "#e3eefa"; l1 = STY[best][0]; l2 = f"{g[best] - ga:+.3f}" + (" *" if sig else " n.s."); nwin += int(bool(sig))
            else:
                bm = g[MB].idxmin(); fc = "#f3c9c4"; l1 = "tuned GA best" if best == "pymoo_tuned" else "random best"; l2 = f"{STY[bm][0]} {g[bm] - ga:+.3f}"
            w = P[(P.regime == t) & (P.budget == b) & (P.method.isin(MB)) & (P.p_holm < .05) & (P.mean_diff_gap > 0)].sort_values("mean_diff_gap", ascending=False)
            ax.add_patch(plt.Rectangle((j, i), 1, 1, fc=fc, ec="white", lw=2)); ax.text(j + .5, i + .27, l1, ha="center", va="center", fontsize=8, weight="bold")
            ax.text(j + .5, i + .52, l2, ha="center", va="center", fontsize=8)
            if len(w): ax.text(j + .5, i + .79, f"worse: {STY[w.method.iloc[0]][0].replace('BoTorch q=', 'BO-q')} {w.mean_diff_gap.iloc[0]:+.3f}*", ha="center", va="center", fontsize=8, color=RED)
    ax.set_xticks(np.arange(4) + .5); ax.set_xticklabels([f"{b} sims" for b in BUD]); ax.set_yticks(np.arange(4) + .5); ax.set_yticklabels([TLAB[t] if not (NF and t == "gripper") else "gripper (k=64)" for t in TASKS])
    ax.xaxis.tick_top(); ax.tick_params(length=0); [sp.set_visible(False) for sp in ax.spines.values()]
    fig.text(.01, .995, textwrap.fill(("Model-based search clearly beats a tuned GA only on the low-dimensional task and, for SA-NSGA-II, at 50 sims on the gripper (k=64 re-evaluation); on the 22-variable task the GP-based methods (GP-BO, BoTorch) are significantly worse" if NF else "Model-based search clearly beats a tuned GA only on the low-dimensional task and early on the noisy gripper; on the 22-variable task the GP-based methods (GP-BO, BoTorch) are significantly worse"), 92), fontsize=8, weight="bold", va="top")
    ax.legend(handles=[Patch(fc="#9ec5ee", label="best is model-based, Holm-significant (*) vs tuned GA"), Patch(fc="#e3eefa", label="best is model-based, not significant (n.s.)"), Patch(fc="#f3c9c4", label="missed: tuned GA or random is best"),
                       Patch(fc="white", ec=RED, label="red line: model-based method significantly worse than the tuned GA, largest gap (BO-q = BoTorch q)")],
              loc="upper left", bbox_to_anchor=(-.2, -.02), ncol=1, frameon=False, fontsize=8)
    fig.text(.01, .004, textwrap.fill("Cell: best method by mean HV gap and its gap difference to the tuned GA (negative = better). 10 seeds; Wilcoxon, Holm within task x budget." + (" Gripper row: each run's non-dominated set at that budget re-evaluated with k=64 trials (noise-free scoring; gaps to a k=64 reference front); other rows use the stored evaluations." if NF else ""), 100), fontsize=8, color="#444", va="bottom")
    fig.subplots_adjust(left=.16, right=.99, top=.85, bottom=.32); fig.savefig(f"{FIG}/fig_regime_map.png", dpi=300); fig.savefig(f"{FIG}/fig_regime_map.pdf"); print("regime_map done; significant model-based wins:", nwin)

if "wallclock" in want:
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0))
    facts = {}
    for ax, (title, runs, reg, step) in zip(axs, [("easy_mj (isolated, 200 sims, seed 0)", "results/raw/timing/runs/easy_mj_{m}_s0.npz", "easy_mj", 4),
                                                  ("gripper_slow (~1 s/sim; isolated, 200 sims, seed 0)", "results/raw/timing_slow/runs/gripper_slow_{m}_s0.npz", "gripper_slow", 4)]):
        p = prob("easy_mj" if reg == "easy_mj" else "gripper")      # gripper_slow uses the frozen gripper normalisation
        ms = ["random", "sa_nsga2", "gp_bo", "pymoo_tuned", "botorch_nehvi_q1", "botorch_nehvi_q5"]
        for m in ms:
            if not os.path.exists(runs.format(m=m)): continue
            d = np.load(runs.format(m=m)); F, el = d["F"], d["elapsed"]; ks, hv = hvcurve(p, F, step); lab, col, ls = STY[m]
            ax.plot(el[ks - 1], hv, ls, color=col, lw=1.4, label=lab); facts[(reg, m)] = (el[-1], hv[-1])
        ax.set_xscale("log"); ax.set_xlabel("wall-clock seconds (simulation + method overhead)"); ax.set_title(title, loc="left"); ax.grid(alpha=.3)
    axs[0].set_ylabel("hypervolume (ref 1.1)"); axs[0].legend(frameon=False, loc="lower right", fontsize=8)
    e = facts[("easy_mj", "botorch_nehvi_q1")][0]; c = facts[("easy_mj", "sa_nsga2")][0]; g = facts[("gripper_slow", "botorch_nehvi_q1")][0]; gg = facts[("gripper_slow", "pymoo_tuned")][0]
    sup(fig, f"At ~50 ms per simulation BoTorch needs {e / c:.0f}x the wall-clock of SA-NSGA-II for 200 sims; at ~1 s per simulation (gripper_slow) it needs {g / gg:.0f}x the tuned GA's time for 200 sims")
    fig.tight_layout(rect=(0, 0, 1, .92)); fig.savefig(f"{FIG}/fig_wallclock.png", dpi=300); fig.savefig(f"{FIG}/fig_wallclock.pdf"); print("wallclock facts", {k: (round(v[0], 1), round(v[1], 3)) for k, v in facts.items()})

if "c3" in want:
    M = pd.read_csv("results/summary/c3/c3_metrics.csv"); M = M[M.n_train == 200]
    S = M.groupby(["regime", "model", "test", "seed"])[["cov90", "cov90_split_cp", "cov90_weighted_cp"]].mean().reset_index()
    OPT = ["pymoo_tuned", "gp_bo", "sa_nsga2", "botorch_nehvi_q1", "botorch_nehvi_q5"]; lab = ["held-\nout", "tuned\nGA", "GP-\nBO", "SA-\nNSGA", "BoTorch\nq=1", "BoTorch\nq=5"]
    fig, axs = plt.subplots(2, 2, figsize=(7.0, 4.6), sharey=True)
    for r, mod in enumerate(["GP", "DeepEnsemble"]):
        for c, reg in enumerate(["easy_mj", "medium_mj"]):
            ax = axs[r, c]; g = S[(S.regime == reg) & (S.model == mod)]
            for k, t in enumerate(["random"] + [f"{o}|all" for o in OPT]):
                h = g[g.test == t]
                for q, (col, nm, fc) in enumerate([("cov90", "raw 90% interval", RED if mod == "DeepEnsemble" else BLUE), ("cov90_split_cp", "split conformal", "#9a9a9a"), ("cov90_weighted_cp", "weighted conformal", "#2c2c2c")]):
                    if t == "random" and q == 2: continue
                    m, e = tci(h[col]); x = k + (q - 1) * .27; ax.bar(x, m, .25, yerr=e, color=fc, capsize=1.5, error_kw=dict(lw=.7), label=None)
            ax.axhline(.9, color="k", ls=":", lw=1); ax.set_xticks(range(6)); ax.set_xticklabels(lab, fontsize=7 if False else 8); ax.set_ylim(0, 1.05)
            ax.set_title(f"{reg} - {mod}", loc="left"); 
        axs[r, 0].set_ylabel("coverage of 90% intervals")
    fig.legend(handles=[Patch(fc=BLUE, label="raw 90% interval (GP)"), Patch(fc=RED, label="raw 90% interval (deep ensemble)"), Patch(fc="#9a9a9a", label="split conformal"), Patch(fc="#2c2c2c", label="weighted conformal")],
               loc="lower center", ncol=4, frameon=False, fontsize=8, columnspacing=1.0, handlelength=1.2)
    sup(fig, "Coverage on optimiser-chosen designs is no lower than on held-out random designs; the raw deep ensemble is over-confident everywhere (red), and conformal intervals restore about 0.9 (dotted line); 10 seeds, 95% CI")
    fig.tight_layout(rect=(0, .06, 1, .93)); fig.savefig(f"{FIG}/fig_c3_final.png", dpi=300); fig.savefig(f"{FIG}/fig_c3_final.pdf"); print("c3 done")

if "warmstart" in want:
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.8), sharey=False); PN = {"claude": "#0b3d91", "gpt": "#4f8fd8", "gemini": "#7fc4f5"}
    for ax, (reg, meth, d, ttl) in zip(axs, [("easy_mj", "botorch_nehvi_q1", "results/raw/llm_warmstart", "easy_mj, BoTorch q=1"), ("easy_mj", "sa_nsga2", "results/raw/llm_warmstart", "easy_mj, SA-NSGA-II"),
                                              ("medium_mj", "sa_nsga2", "results/raw/llm_warmstart_medium", "medium_mj, SA-NSGA-II")]):
        p = prob(reg); ks = None
        L = np.array([hvcurve(p, np.load(f"results/raw/main/runs/{reg}_{meth}_s{s}.npz")["F"][:200], 5)[1] for s in range(3)]); ks = hvcurve(p, np.load(f"results/raw/main/runs/{reg}_{meth}_s0.npz")["F"][:200], 5)[0]
        def band(C, col, lab):
            m = C.mean(0); e = stats.t.ppf(.975, len(C) - 1) * C.std(0, ddof=1) / np.sqrt(len(C)); ax.plot(ks, m, color=col, lw=1.3, label=lab); ax.fill_between(ks, m - e, m + e, color=col, alpha=.18, lw=0)
        band(L, "#7f7f7f", "cold (LHS start)")
        for mod in ("claude", "gpt", "gemini"):
            C = np.array([hvcurve(p, np.load(f"{d}/{mod}_rep{r}_{meth}.npz")["F"][:200], 5)[1] for r in (1, 2, 3)]); band(C, PN[mod], f"{mod} start")
        ax.set_title(ttl, loc="left"); ax.set_xlabel("true simulations"); ax.grid(alpha=.3)
    axs[0].set_ylabel("hypervolume (ref 1.1)"); axs[0].legend(frameon=False, loc="lower right", fontsize=8)
    sup(fig, "An LLM start gives a head start of tens of simulations, but the cold start catches up by 200 sims on easy_mj; on medium_mj the LLM starts stay ahead, within noise (3 reps, exploratory; bands = 95% CI)")
    fig.tight_layout(rect=(0, 0, 1, .92)); fig.savefig(f"{FIG}/fig_warmstart.png", dpi=300); fig.savefig(f"{FIG}/fig_warmstart.pdf"); print("warmstart done")
