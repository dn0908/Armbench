"""Cost-sweep crossover. wall-clock(c) for method m to reach a target HV = overhead_m(n_m) + n_m * c, c = cost per simulation (1 ms .. 60 s).
 * overhead_m(n) = elapsed - cumulative simulator time of the ISOLATED timing run (results/raw/timing, seed 0, 200 sims; n=1 run per cell);
   beyond 200 sims the overhead is a log-log power-law extrapolation (marked 'projected').
 * n_m = simulations method m needs to reach the target on its MEAN headline curve (10 seeds, results/raw/main/runs); bootstrap over seeds (500 resamples) for the CI.
 * targets: tuned GA's mean HV at 200 sims (matched budget; measured overhead only) and at 500 sims (overhead projected beyond 200).
 * c* = cost per simulation above which method m reaches the target in less wall-clock than the tuned GA:  c* = (ovh_m(n_m) - ovh_GA(N)) / (N - n_m).
Check of the formula on the isolated gripper_slow runs (results/raw/timing_slow): predicted = ovh_fast-gripper(200) + 200 * mean simulator cost of the slow run vs measured.
Outputs results/summary/crossover_{cstar,validation,percost}.csv, figs/fig_crossover.{png,pdf}."""
import os, sys, textwrap, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
REF = REFS[PRIMARY_REF]; A = "results/summary"; FIG = f"{A}/figs"; os.makedirs(FIG, exist_ok=True)
TASKS = ["easy_mj", "medium_mj", "spatial", "gripper"]; MB = ["botorch_nehvi_q1", "botorch_nehvi_q5", "gp_bo", "sa_nsga2"]; GA = "pymoo_tuned"
ALL = MB + [GA, "random"]; NAME = {"botorch_nehvi_q1": "BoTorch q=1", "botorch_nehvi_q5": "BoTorch q=5", "gp_bo": "GP-BO", "sa_nsga2": "SA-NSGA-II", "pymoo_tuned": "tuned GA", "random": "random"}
COL = {"botorch_nehvi_q1": ("#0b3d91", "-"), "botorch_nehvi_q5": ("#4f8fd8", "-"), "gp_bo": ("#2e86c1", "--"), "sa_nsga2": ("#5dade2", "-."), "pymoo_tuned": ("#4d4d4d", "-"), "random": ("#b0b0b0", "-")}
GRID = np.arange(5, 501, 5); CS = np.logspace(-3, np.log10(60), 200)
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False})
def ovh_curve(path):
    d = np.load(path); return d["elapsed"] - np.cumsum(d["sim_time"]), d["sim_time"], d["elapsed"]
def ovh_at(o, n):
    """overhead after n sims: measured for n<=200, log-log power-law extrapolation (fit on n in [50,200]) beyond; returns (value, projected?)"""
    o = np.maximum(o, 0.0)
    if n <= len(o): return float(np.interp(n, np.arange(1, len(o) + 1), o)), False
    k = np.arange(50, len(o) + 1); y = o[k - 1]
    if y.max() <= 1e-9: return 0.0, True
    b, a = np.polyfit(np.log(k), np.log(np.maximum(y, 1e-9)), 1); return float(np.exp(a) * n ** b), True
def reach(curve, T):
    i = np.where(curve >= T)[0]
    if len(i) == 0: return np.inf
    j = i[0]; return float(GRID[j]) if j == 0 else float(np.interp(T, [curve[j - 1], curve[j]], [GRID[j - 1], GRID[j]]))
rng = np.random.default_rng(0); rows = []; curves = {}; ovh = {}
for reg in TASKS:
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    C = {m: np.array([[hypervolume(p.normalise(np.load(f"results/raw/main/runs/{reg}_{m}_s{s}.npz")["F"][:k]), REF) for k in GRID] for s in range(10)]) for m in ALL}
    curves[reg] = C; ovh[reg] = {m: ovh_curve(f"results/raw/timing/runs/{reg}_{m}_s0.npz")[0] for m in ALL}
    for N in (200, 500):
        iN = int(np.where(GRID == N)[0][0]); T = C[GA].mean(0)[iN]; og, pg = ovh_at(ovh[reg][GA], N)
        for m in MB + ["random"]:
            nm = reach(C[m].mean(0), T); boot = []
            for _ in range(500):
                idx = rng.integers(0, 10, 10); tb = C[GA][idx].mean(0)[iN]; boot.append(reach(C[m][idx].mean(0), tb))
            boot = np.array(boot)
            def cstar(n_):
                if not np.isfinite(n_) or n_ >= N: return np.inf
                om, _ = ovh_at(ovh[reg][m], n_); return 0.0 if om <= og else (om - og) / (N - n_)
            cs = cstar(nm); cb = np.array([cstar(x) for x in boot])
            rows.append(dict(task=reg, target=f"GA HV@{N}", method=NAME[m], target_hv=T, sims_needed=nm, sims_needed_ci_lo=np.nanpercentile(boot[np.isfinite(boot)], 2.5) if np.isfinite(boot).any() else np.inf,
                             sims_needed_ci_hi=np.nanpercentile(boot[np.isfinite(boot)], 97.5) if np.isfinite(boot).any() else np.inf, share_boot_reaching=float(np.isfinite(boot).mean()),
                             overhead_method_s=ovh_at(ovh[reg][m], nm)[0] if np.isfinite(nm) else np.nan, overhead_GA_s=og, overhead_projected=bool(N > 200),
                             c_star_s=cs, c_star_boot_median=float(np.median(cb)) if len(cb) else np.nan, c_star_ci_lo=float(np.percentile(cb, 2.5)), c_star_ci_hi=float(np.percentile(cb, 97.5)), share_boot_never=float(np.isinf(cb).mean())))
R = pd.DataFrame(rows); R.to_csv(f"{A}/crossover_cstar.csv", index=False); print(R[["task", "target", "method", "sims_needed", "c_star_s", "c_star_ci_lo", "c_star_ci_hi", "share_boot_never"]].round(3).to_string(index=False))
# validation on gripper_slow (isolated, 200 sims, seed 0)
V = []
for m in ["random", "pymoo_tuned", "sa_nsga2", "gp_bo", "botorch_nehvi_q1", "botorch_nehvi_q5"]:
    f = f"results/raw/timing_slow/runs/gripper_slow_{m}_s0.npz"
    if not os.path.exists(f): continue
    o, s, e = ovh_curve(f"results/raw/timing/runs/gripper_{m}_s0.npz"); os_, ss, es = ovh_curve(f)
    pred = max(o[-1], 0) + 200 * ss.mean(); V.append(dict(method=NAME[m], predicted_s=pred, measured_s=es[-1], error_pct=100 * (pred - es[-1]) / es[-1], overhead_fast_s=o[-1], overhead_slow_measured_s=os_[-1], slow_cost_per_eval_s=ss.mean()))
V = pd.DataFrame(V); V.to_csv(f"{A}/crossover_validation.csv", index=False); print(V.round(2).to_string(index=False))
# per-evaluation cost per task (mean, 95% CI across the evaluations inside each timing run) + pooled per task
from scipy import stats
P = []
for reg, d in [(t, "results/raw/timing/runs/{t}_{m}_s0.npz") for t in TASKS] + [("gripper_slow", "results/raw/timing_slow/runs/gripper_slow_{m}_s0.npz")]:
    allv = []
    for m in ALL:
        f = d.format(t=reg, m=m)
        if not os.path.exists(f): continue
        s = np.load(f)["sim_time"]; allv.append(s); ci = stats.t.ppf(.975, len(s) - 1) * s.std(ddof=1) / np.sqrt(len(s)); P.append(dict(task=reg, method=NAME[m], n_evals=len(s), mean_ms=1000 * s.mean(), ci95_ms=1000 * ci))
    s = np.concatenate(allv); P.append(dict(task=reg, method="ALL (pooled)", n_evals=len(s), mean_ms=1000 * s.mean(), ci95_ms=1000 * stats.t.ppf(.975, len(s) - 1) * s.std(ddof=1) / np.sqrt(len(s))))
pd.DataFrame(P).to_csv(f"{A}/crossover_percost.csv", index=False)
# figure: wall-clock to reach the tuned GA's HV@200 vs cost per sim
fig, axs = plt.subplots(2, 2, figsize=(7.0, 5.2), sharex=True)
lab = {"easy_mj": "easy (5 var)", "medium_mj": "medium (12)", "spatial": "spatial (22)", "gripper": "gripper (noisy)"}
for ax, reg in zip(axs.ravel(), TASKS):
    C = curves[reg]; iN = int(np.where(GRID == 200)[0][0]); T = C[GA].mean(0)[iN]
    for m in ALL:
        nm = 200 if m == GA else reach(C[m].mean(0), T)
        if not np.isfinite(nm) or (m != GA and nm >= 200): continue
        col, ls = COL[m]; ax.plot(CS, ovh_at(ovh[reg][m], nm)[0] + nm * CS, ls, color=col, lw=1.4, label=f"{NAME[m]} ({nm:.0f} sims)")
    for r in R[(R.task == reg) & (R.target == "GA HV@200")].itertuples():
        if 0 < r.c_star_s < 60: ax.axvline(r.c_star_s, color="#0b3d91", lw=.6, ls=":")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(lab[reg], loc="left"); ax.grid(alpha=.3); ax.legend(frameon=False, loc="upper left", fontsize=7, labelspacing=.3, borderaxespad=.1)
for ax in axs[1]: ax.set_xlabel("cost per simulation (s)")
for ax in axs[:, 0]: ax.set_ylabel("wall-clock to reach the\ntuned GA's HV at 200 sims (s)")
cs = R[R.target == "GA HV@200"]
def cfmt(task, meth):
    v = cs[(cs.task == task) & (cs.method == meth)].c_star_s
    return "never" if (len(v) == 0 or not np.isfinite(v.iloc[0])) else (f"{v.iloc[0]:.0f} s" if v.iloc[0] >= 10 else f"{v.iloc[0]:.1f} s")
fig.text(.01, .995, textwrap.fill(f"BoTorch q=1 beats the tuned GA's wall-clock only when a simulation costs more than {cfmt('easy_mj', 'BoTorch q=1')} (easy) or {cfmt('gripper', 'BoTorch q=1')} (gripper); on medium_mj it needs {cfmt('medium_mj', 'BoTorch q=1')} (wide CI) and on spatial it never does", 92), fontsize=8, weight="bold", va="top")
fig.tight_layout(rect=(0, 0, 1, .9)); fig.savefig(f"{FIG}/fig_crossover.png", dpi=300); fig.savefig(f"{FIG}/fig_crossover.pdf")
