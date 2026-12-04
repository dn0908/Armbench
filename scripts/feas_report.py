"""Feasibility-aware BoTorch (spatial, 200 sims): variant (classifier-weighted + valid-only objective GPs, seeds 0-9), ablation (valid-only GPs, no classifier, seeds 0-4),
vs headline BoTorch q=1 and tuned GA, paired by seed. CPU only.
Writes results/summary/feas_summary.csv, feas_paired.csv, feas_per_seed.csv, figs/fig_feasibility.{png,pdf}.   usage: python scripts/feas_report.py"""
import os, sys, textwrap, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
REF = REFS[PRIMARY_REF]; A = "results/summary"; N0 = 45; PEN = np.array([1.0, 400.0, 400.0])
p = get_problem("spatial"); b = MJ_BOUNDS["spatial"]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
G = pd.read_csv(f"{A}/c1_gap_table.csv"); href = G[G.regime == "spatial"].hv_ref.iloc[0]
# key: (label, path, colour, seeds)
SRC = {"feas": ("BoTorch q=1 + feasibility model (n=10)", "results/raw/feas/runs/spatial_botorch_nehvi_q1_feas_s{s}.npz", "#4f8fd8", range(10)),
       "validonly": ("ablation: valid-only GPs, no classifier (n=10)", "results/raw/feas/runs/spatial_botorch_nehvi_q1_validonly_s{s}.npz", "#9cc3ee", range(10)),
       "botorch": ("BoTorch q=1 (headline, n=10)", "results/raw/main/runs/spatial_botorch_nehvi_q1_s{s}.npz", "#0b3d91", range(10)),
       "ga": ("tuned GA (n=10)", "results/raw/main/runs/spatial_pymoo_tuned_s{s}.npz", "#4d4d4d", range(10))}
if all(os.path.exists(f"results/raw/feas/runs/spatial_botorch_nehvi_q1_tr_feas_s{s}.npz") for s in range(5)):
    SRC["tr"] = ("trust-region + classifier (option C, n=5)", "results/raw/feas/runs/spatial_botorch_nehvi_q1_tr_feas_s{s}.npz", "#6a3d9a", range(5))
tci = lambda x: stats.t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
rows, curves = [], {}
for k, (lab, pat, col, seeds) in SRC.items():
    cs = []
    for s in seeds:
        d = np.load(pat.format(s=s)); F = d["F"][:200]; assert len(F) == 200, (k, s, len(F))
        inv = np.all(np.isclose(F, PEN), axis=1); ovh = (d["elapsed"][:200][-1] - d["sim_time"][:200].sum())
        r = dict(method=k, seed=s, invalid_all=inv.mean(), invalid_after_init=inv[N0:].mean(), n_invalid_after_init=int(inv[N0:].sum()), overhead_s=ovh, overhead_per_sim_s=ovh / 200,
                 overhead_per_bo_sim_s=ovh / (200 - N0) if k != "ga" else np.nan, sim_s=d["sim_time"][:200].sum())
        for bud in (50, 100, 200): r[f"gap{bud}"] = 1 - hypervolume(p.normalise(F[:bud]), REF) / href
        rows.append(r); cs.append([1 - hypervolume(p.normalise(F[:n]), REF) / href for n in range(10, 201, 10)])
    curves[k] = np.array(cs)
D = pd.DataFrame(rows); D.to_csv(f"{A}/feas_per_seed.csv", index=False)
S = []
for k in SRC:
    g = D[D.method == k]; r = dict(key=k, method=SRC[k][0], n=len(g))
    for c in ("gap50", "gap100", "gap200", "invalid_all", "invalid_after_init", "overhead_per_sim_s", "overhead_per_bo_sim_s", "sim_s"): r[c] = g[c].mean(); r[c + "_ci95"] = tci(g[c].values)
    S.append(r)
S = pd.DataFrame(S); S.to_csv(f"{A}/feas_summary.csv", index=False)
# paired comparisons (a - b; negative = a better).  Holm over the two primary comparisons (variant vs headline, variant vs tuned GA) within each budget.
def paired(a, b_, bud, seeds):
    fa = D[D.method == a].set_index("seed").loc[list(seeds)]; fb = D[D.method == b_].set_index("seed").loc[list(seeds)]
    diff = (fa[f"gap{bud}"] - fb[f"gap{bud}"]).values
    try: pw = stats.wilcoxon(diff).pvalue
    except ValueError: pw = np.nan
    sd = diff.std(ddof=1)
    return dict(a=a, b=b_, budget=bud, n=len(diff), mean_diff_gap=diff.mean(), ci95=tci(diff), n_better=int((diff < 0).sum()), wilcoxon_p_exact=pw, d_z=diff.mean() / sd if sd > 0 else np.nan)
Pr = []
for bud in (50, 100, 200):
    pair = [paired("feas", "botorch", bud, range(10)), paired("feas", "ga", bud, range(10))]
    ps = np.array([q["wilcoxon_p_exact"] for q in pair]); o = np.argsort(ps); hol = np.empty(2); run = 0
    for rank, i in enumerate(o): run = max(run, (2 - rank) * ps[i]); hol[i] = min(1, run)
    for q, h in zip(pair, hol): q["holm_p"] = h; q["family"] = "primary (Holm over 2)"
    Pr += pair
    pair2 = [paired("validonly", "feas", bud, range(10)), paired("validonly", "botorch", bud, range(10))]
    ps = np.array([q["wilcoxon_p_exact"] for q in pair2]); o = np.argsort(ps); hol = np.empty(2); run = 0
    for rank, i in enumerate(o): run = max(run, (2 - rank) * ps[i]); hol[i] = min(1, run)
    for q, h in zip(pair2, hol): q["holm_p"] = h; q["family"] = "ablation vs variant / vs headline (Holm over 2)"
    Pr += pair2
    q = paired("validonly", "ga", bud, range(10)); q["holm_p"] = np.nan; q["family"] = "ablation vs tuned GA, uncorrected"; Pr.append(q)
    if "tr" in SRC:
        for b_ in ("feas", "botorch", "ga", "validonly"):
            q = paired("tr", b_, bud, range(5)); q["holm_p"] = np.nan; q["family"] = "option C (n=5, exploratory, uncorrected)"; Pr.append(q)
Pr = pd.DataFrame(Pr); Pr.to_csv(f"{A}/feas_paired.csv", index=False)
pd.set_option("display.width", 250); print(S.round(4).T.to_string()); print(Pr.round(4).to_string(index=False))
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
xs = np.arange(10, 201, 10)
for k, (lab, _, col, _) in SRC.items():
    m = curves[k].mean(0); e = np.array([tci(curves[k][:, i]) for i in range(len(xs))])
    axs[0].plot(xs, m, color=col, lw=1.6, ls="--" if k == "botorch" else "-", label=lab); axs[0].fill_between(xs, m - e, m + e, color=col, alpha=.12, lw=0)
axs[0].set_ylim(0.05, 0.68); axs[0].axvline(N0, color="k", lw=.5, ls=":"); axs[0].text(N0 - 2, 0.07, "LHS start | BO", fontsize=7, va="bottom", ha="right")
axs[0].set_xlabel("simulations (invalid ones count)"); axs[0].set_ylabel("HV gap (lower is better)"); axs[0].set_xlim(10, 200); axs[0].grid(alpha=.3); axs[0].legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 1.0), fontsize=7)
for i, (k, (lab, _, col, _)) in enumerate(SRC.items()):
    g = D[D.method == k]; v = g.invalid_after_init.values * 100; axs[1].bar(i, v.mean(), color=col, alpha=.55)
    axs[1].scatter(np.full(len(v), i) + np.linspace(-.18, .18, len(v)), v, s=14, color=["#c0392b" if x > 50 else "k" for x in v], zorder=3)
    axs[1].text(i, max(v.max(), v.mean()) + 2.5, f"{v.mean():.1f}%", ha="center", fontsize=7)
axs[1].set_ylim(0, 112)
XL = {"feas": "feas.\nmodel", "validonly": "valid-\nonly", "botorch": "BoTorch\nq=1", "ga": "tuned\nGA", "tr": "trust\nregion"}
axs[1].set_xticks(range(len(SRC))); axs[1].set_xticklabels([XL[k] for k in SRC]); axs[1].set_ylabel("invalid proposals after LHS (%), dots = seeds")
TITLE = os.environ.get("FEAS_TITLE", "")
if not TITLE:
    g_ = lambda k: S[S.key == k].iloc[0]; P = lambda a, b_, bud=200: Pr[(Pr.a == a) & (Pr.b == b_) & (Pr.budget == bud) & (Pr.n == (5 if a == "tr" else 10))].iloc[0]
    pb, pg = P("feas", "botorch"), P("feas", "ga"); va = D[D.method == "validonly"]; stuck = int((va.invalid_after_init > .5).sum())
    TITLE = (f"A feasibility model beats headline BoTorch in {pb.n_better}/10 seeds (gap {g_('feas').gap200:.3f} vs {g_('botorch').gap200:.3f}) and tuned GA in {pg.n_better}/10 ({g_('ga').gap200:.3f}; Holm p={pg.holm_p:.3f}); "
             f"without the classifier {stuck} of {len(va)} seeds stalled on invalid proposals")
fig.suptitle(textwrap.fill(TITLE, 95), fontsize=8, weight="bold", x=.01, ha="left", y=.995, va="top"); fig.tight_layout(rect=(0, 0, 1, .93))
fig.savefig(f"{A}/figs/fig_feasibility.png", dpi=300); fig.savefig(f"{A}/figs/fig_feasibility.pdf")
