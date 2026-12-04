"""A. 'Why' plot: GP held-out nRMSE (GP fit on the first 200 designs of each headline random run, tested on that run's remaining designs, seeds 0-9)
vs BoTorch q=1 HV-gap advantage over the tuned GA at 200 sims (paired over seeds). CPU only, no new optimisation runs.
Outputs results/summary/why_nrmse.csv, why_points.csv, figs/fig_why.{png,pdf}.   usage: OMP_NUM_THREADS=1 python scripts/why_fig.py"""
import os, sys, textwrap, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.dirname(__file__))
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.instances import get_problem
from methods.base import to_u
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
from robot_arm_bench.surrogates import GP, MultiSurrogate
REF = REFS[PRIMARY_REF]; RUNS = "results/raw/main/runs"; A = "results/summary"; NTR = 200
TASKS = ["easy_mj", "medium_mj", "spatial", "gripper"]; TLAB = {"easy_mj": "easy (5 var)", "medium_mj": "medium (12)", "spatial": "spatial (22)", "gripper": "gripper (noisy)"}
tci = lambda x: stats.t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x))
G = pd.read_csv(f"{A}/c1_gap_table.csv")
rows, adv = [], []
for reg in TASKS:
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    href = G[(G.regime == reg)].hv_ref.iloc[0]; pen = None
    for s in range(10):
        d = np.load(f"{RUNS}/{reg}_random_s{s}.npz"); X, F = d["X"], d["F"]; U = to_u(p, X)
        Fn = p.normalise(F); valid = ~(Fn >= Fn.max(0) - 1e-12).all(1) if False else np.ones(len(F), bool)
        for tag, mask in (("all", np.ones(len(F), bool)), ("valid", None)):
            if mask is None:   # exclude penalty designs (identical F rows equal to the problem penalty) from train and test
                pf = F.max(0); mask = ~np.all(np.isclose(F, np.asarray(getattr(p, "PENALTY", pf)) if hasattr(p, "PENALTY") else pf), axis=1) if False else None
            if tag == "valid":
                from collections import Counter
                key = [tuple(np.round(f, 9)) for f in F]; c = Counter(key); top, cnt = c.most_common(1)[0]
                mask = np.array([k != top for k in key]) if cnt > 3 else np.ones(len(F), bool)
            idx = np.where(mask)[0]; tr = idx[idx < NTR]; te = idx[idx >= NTR]
            sc = F[tr].max(0) - F[tr].min(0); sc[sc == 0] = 1
            sur = MultiSurrogate(lambda: GP(p.n_var, refit_every=1, seed=s), 3).fit(U[tr], F[tr]); m = sur.predict(U[te])[0]
            nr = np.sqrt(np.mean(((m - F[te]) / sc) ** 2, 0))
            rows.append(dict(regime=reg, seed=s, set=tag, n_train=len(tr), n_test=len(te), nrmse_mean=nr.mean(), nrmse_reach=nr[0], nrmse_torque=nr[1], nrmse_sag=nr[2]))
    for s in range(10):
        g = {m: 1 - hypervolume(p.normalise(np.load(f"{RUNS}/{reg}_{m}_s{s}.npz")["F"][:200]), REF) / href for m in ("botorch_nehvi_q1", "pymoo_tuned")}
        adv.append(dict(regime=reg, seed=s, gap_botorch=g["botorch_nehvi_q1"], gap_ga=g["pymoo_tuned"], adv=g["pymoo_tuned"] - g["botorch_nehvi_q1"]))
N = pd.DataFrame(rows); N.to_csv(f"{A}/why_nrmse.csv", index=False); V = pd.DataFrame(adv); V.to_csv(f"{A}/why_advantage_per_seed.csv", index=False)
pts = []
for reg in TASKS:
    a = V[V.regime == reg]; r = dict(regime=reg, adv_mean=a.adv.mean(), adv_ci95=tci(a.adv.values), gap_botorch=a.gap_botorch.mean(), gap_ga=a.gap_ga.mean())
    for tag in ("all", "valid"):
        n = N[(N.regime == reg) & (N.set == tag)]; r[f"nrmse_{tag}"] = n.nrmse_mean.mean(); r[f"nrmse_{tag}_ci95"] = tci(n.nrmse_mean.values)
        for o in ("reach", "torque", "sag"): r[f"nrmse_{tag}_{o}"] = n[f"nrmse_{o}"].mean()
    r["n_train_valid_mean"] = N[(N.regime == reg) & (N.set == "valid")].n_train.mean(); r["n_test_valid_mean"] = N[(N.regime == reg) & (N.set == "valid")].n_test.mean()
    pts.append(r)
P = pd.DataFrame(pts); P.to_csv(f"{A}/why_points.csv", index=False)
chk = G[(G.budget == 200) & (G.method.isin(["botorch_nehvi_q1", "pymoo_tuned"]))].pivot(index="regime", columns="method", values="gap_mean")
print("check vs c1_gap_table (gap@200):", np.abs(chk.loc[TASKS, "botorch_nehvi_q1"].values - P.gap_botorch.values).max(), np.abs(chk.loc[TASKS, "pymoo_tuned"].values - P.gap_ga.values).max())
pd.set_option("display.width", 250); print(P.round(4).to_string(index=False))
rho_all = stats.spearmanr(P.nrmse_all, P.adv_mean); rho_val = stats.spearmanr(P.nrmse_valid, P.adv_mean); print("spearman", rho_all, rho_val)
BLUE, RED, GREY = "#1f5fa8", "#c0392b", "#7f7f7f"
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.1), sharey=True)
for ax, tag, ttl in zip(axs, ("all", "valid"), ("all designs", "penalty (invalid) designs excluded")):
    for _, r in P.iterrows():
        sig = r.adv_mean - r.adv_ci95 > 0; worse = r.adv_mean + r.adv_ci95 < 0; col = RED if worse else (BLUE if sig else GREY)
        ax.errorbar(r[f"nrmse_{tag}"], r.adv_mean, xerr=r[f"nrmse_{tag}_ci95"], yerr=r.adv_ci95, fmt="o", color=col, ms=5, capsize=2, lw=1)
        ax.annotate(TLAB[r.regime], (r[f"nrmse_{tag}"], r.adv_mean), xytext=(4, 5), textcoords="offset points", fontsize=8)
    ax.axhline(0, color="k", lw=.6); ax.grid(alpha=.3); ax.set_xlabel("GP held-out nRMSE (mean of 3 objectives)"); ax.set_title(ttl, loc="left")
axs[0].set_ylabel("BoTorch q=1 HV-gap advantage\nover tuned GA at 200 sims (>0 = better)")
ua = P.set_index("regime"); order = P.sort_values("nrmse_all").regime.tolist()
txt = (f"BoTorch's edge over the tuned GA is largest where the GP is accurate (easy) and reverses on spatial, but spatial's GP error is mostly the invalid-design cliff "
       f"(nRMSE {ua.loc['spatial','nrmse_all']:.2f} with, {ua.loc['spatial','nrmse_valid']:.2f} without it); Spearman rho {rho_all.statistic:.1f} / {rho_val.statistic:.1f}, n=4 tasks")
fig.suptitle(textwrap.fill(txt, 95), fontsize=8, weight="bold", x=.01, ha="left", y=.99, va="top"); fig.tight_layout(rect=(0, 0, 1, .88))
os.makedirs(f"{A}/figs", exist_ok=True); fig.savefig(f"{A}/figs/fig_why.png", dpi=300); fig.savefig(f"{A}/figs/fig_why.pdf")
