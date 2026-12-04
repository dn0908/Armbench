"""C3 table + figure with 95% t-CIs over test seeds (CI on every number; n shown, flagged if n<5).  usage: python scripts/c3_report.py [--ntrain 200]
Test sets: 'random' (held-out random designs) and, per optimiser, its CHOSEN designs (sims after the shared initial design): all / early half / late half."""
import argparse
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ap = argparse.ArgumentParser(); ap.add_argument("--ntrain", type=int, default=200); a = ap.parse_args()
O = "results/summary/c3"; M = pd.read_csv(f"{O}/c3_metrics.csv"); R = pd.read_csv(f"{O}/c3_resim.csv")
M = M[M.n_train == a.ntrain]; R = R[R.n_train == a.ntrain]
def ci(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), stats.t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan, len(x)) if len(x) else (np.nan, np.nan, 0)
cols = ["nrmse", "cov90", "width90", "auroc", "cov90_split_cp", "cov90_weighted_cp", "w_ess_cal", "med_abs_err_frac", "auroc_uninformative"]
S = M.groupby(["regime", "model", "test", "seed"])[cols].mean().reset_index()        # mean over the 3 objectives per seed
fmt = lambda t: "n/a" if not np.isfinite(t[0]) else (f"{t[0]:.3f} ± {t[1]:.3f}" if np.isfinite(t[1]) else f"{t[0]:.3f} (n=1, no CI)")
OPT = ["pymoo_tuned", "gp_bo", "sa_nsga2", "botorch_nehvi_q1", "botorch_nehvi_q5"]; PARTS = ["all", "early", "late", "seq"]
order = ["random"] + [f"{o}|{p}" for o in OPT for p in PARTS]
rows = []
for (reg, mod), g in S.groupby(["regime", "model"]):
    for t in order:
        h = g[g.test == t]
        if len(h): rows.append(dict(regime=reg, model=mod, set=t.replace("|", " / "), n_seeds=len(h), **{c: fmt(ci(h[c])) for c in cols}, auroc_flag=("†" if h.auroc_uninformative.mean() > .5 else ""), hv_pred="", hv_true="", hv_ratio=""))
    h = R[(R.regime == reg) & (R.model == mod)]
    if len(h): rows.append(dict(regime=reg, model=mod, set="re-simulation gap (surrogate-chosen fronts)", n_seeds=len(h), **{c: "" for c in cols}, auroc_flag="",
                                hv_pred=fmt(ci(h.hv_pred)), hv_true=fmt(ci(h.hv_true)), hv_ratio=fmt(ci(h.ratio))))
T = pd.DataFrame(rows); T.to_csv(f"{O}/c3_table_ntrain{a.ntrain}.csv", index=False)
md = [f"# C3 table (n_train={a.ntrain}; mean ± 95% t-CI over test seeds; objective-mean per seed; width90 in units of the training range; n<5 flagged)\n",
      "Optimiser sets = designs CHOSEN by the optimiser (sims after the shared initial design); early/late = first/second half of those; seq = surrogate trained on the run's own first 100 designs, tested on its next 50 chosen designs (n_train=100 table only). Weighted CP: weights clipped at the 99th percentile; calibration set = 500 random designs.\n",
      "| regime | model | test set | n | nRMSE | cov90 (Gauss) | width90 | AUROC top-20% err (†=median err <1% of range: uninformative) | median abs err / range | cov90 split CP | cov90 weighted CP | ESS of cal weights (of 500) | HV pred | HV true | true/pred |", "|" + "---|" * 15]
for r in T.itertuples():
    md.append(f"| {r.regime} | {r.model} | {r.set} | {r.n_seeds}{' ⚠n<5' if r.n_seeds < 5 else ''} | {r.nrmse} | {r.cov90} | {r.width90} | {r.auroc}{r.auroc_flag} | {r.med_abs_err_frac} | {r.cov90_split_cp} | {r.cov90_weighted_cp} | {r.w_ess_cal} | {r.hv_pred} | {r.hv_true} | {r.hv_ratio} |")
open(f"{O}/c3_table_ntrain{a.ntrain}.md", "w").write("\n".join(md) + "\n")
MODELS = [("GP", "#1b9e77"), ("DeepEnsemble", "#7570b3")]; short = lambda o: o.replace("botorch_nehvi_", "BoTorch ").replace("_", " ")
fig, ax = plt.subplots(3, 2, figsize=(14, 11), sharey=True)
def bar(a_, x, h, col, hatch=None, label=None, w=.17):
    m, e, n = ci(h.cov90); a_.bar(x, m, w, yerr=0 if np.isnan(e) else e, color=col, hatch=hatch, edgecolor="k", linewidth=.4, capsize=2, label=label)
    a_.scatter([x] * len(h), h.cov90, s=6, color="k", zorder=3)
for k, reg in enumerate(["easy_mj", "medium_mj"]):
    top, bot, sq = ax[0, k], ax[1, k], ax[2, k]
    for mi, (mod, col) in enumerate(MODELS):
        g = S[(S.regime == reg) & (S.model == mod)]
        for ti, t in enumerate(["random"] + [f"{o}|all" for o in OPT]):
            h = g[g.test == t]
            if not len(h): continue
            x = ti + (mi - .5) * .36; bar(top, x, h, col, w=.34, label=f"{mod}, raw 90% interval" if ti == 0 else None)
            for c, mk, lab in (("cov90_split_cp", "D", "split conformal"), ("cov90_weighted_cp", "^", "weighted conformal")):
                if h[c].notna().any(): top.scatter(x, h[c].mean(), marker=mk, s=36, facecolor="white", edgecolor="k", zorder=4, label=lab if (ti, mi) in ((0, 0), (1, 0)) else None)
        for oi, o in enumerate(OPT):
            for pi, (part, hatch) in enumerate((("early", "//"), ("late", None))):
                h = g[g.test == f"{o}|{part}"]
                if len(h): bar(bot, oi + (mi * 2 + pi - 1.5) * .2, h, col, hatch=hatch, label=f"{mod} {part}" if oi == 0 else None)
        for oi, o in enumerate(OPT):
            h = g[g.test == f"{o}|seq"]
            if len(h): bar(sq, oi + (mi - .5) * .36, h, col, w=.34, label=mod if oi == 0 else None)
    for a_, ttl, labs in ((top, f"{reg}: 90% coverage, random vs optimiser-chosen designs (all)", ["random\n(held out)"] + [short(o) for o in OPT]),
                          (bot, f"{reg}: optimiser-chosen designs, early vs late half of each run", [short(o) for o in OPT]),
                          (sq, f"{reg}: sequential (train on run's first 100, test on next 50 chosen)", [short(o) for o in OPT])):
        a_.axhline(.9, color="r", ls="--", lw=1); a_.set_title(ttl, fontsize=10); a_.set_xticks(range(len(labs))); a_.set_xticklabels(labs, fontsize=8); a_.set_ylim(0, 1.05)
        h_, l_ = a_.get_legend_handles_labels(); a_.legend(dict(zip(l_, h_)).values(), dict(zip(l_, h_)).keys(), fontsize=6.5, loc="lower left", ncol=2)
for r_ in range(3): ax[r_, 0].set_ylabel("coverage (mean ± 95% CI over seeds; dots = seeds)", fontsize=8)
fig.suptitle(f"C3: coverage of 90% intervals (n_train={a.ntrain}); chosen designs exclude the shared initial design", fontsize=10)
fig.tight_layout(rect=(0, 0, 1, .97)); fig.savefig(f"{O}/fig_c3_coverage_ntrain{a.ntrain}.png", dpi=150); print("\n".join(md[:14]))
