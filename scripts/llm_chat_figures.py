"""Figures for the chat-based LLM pilot. (a) HV dot plot, (b) objective-space scatter vs pooled Pareto front, (c) MuJoCo gallery of
each model's best compromise design. CPU only (MuJoCo software EGL). usage: python scripts/llm_study/replies_figures.py"""
import os, sys
os.environ.setdefault("MUJOCO_GL", "egl"); os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
os.environ.setdefault("EGL_PLATFORM", "surfaceless")
os.environ.setdefault("__EGL_VENDOR_LIBRARY_FILENAMES", "/usr/share/glvnd/egl_vendor.d/50_mesa.json")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, pandas as pd, mujoco
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from robot_arm_bench.problems import PROBLEMS
from robot_arm_bench.mujoco import arm as mjarm
from robot_arm_bench.protocol import REFS

OUT = "llm_study/scores"
COL = {"claude": "#D55E00", "gemini": "#0072B2", "gpt": "#009E73"}
MK = {"easy_named": "o", "easy_obfuscated": "x", "medium_named": "o"}
comp = pd.read_csv(f"{OUT}/comparators.csv"); runs = pd.read_csv(f"{OUT}/runs_scored.csv")
des = pd.read_csv(f"{OUT}/designs_scored.csv")
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

# ------------------------------------------------------------------ (a) dot plot
METH = [("random_iid_new", "random (iid, new)"), ("lhs_shared_init", "LHS shared init (= every method at N)"), ("handbook", "handbook rule"),
        ("nsga2_tuned", "GA (numpy NSGA-II, tuned)"), ("pymoo_tuned", "GA (pymoo, tuned)"), ("sa_nsga2", "surrogate-assisted GA"),
        ("gp_bo", "GP-BO (numpy)"), ("botorch_ehvi_q1", "BoTorch qEHVI q=1 (legacy run)")]
fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.6), sharex=False)
for ax, regime in zip(axs, ("easy", "medium")):
    n = {"easy": 20, "medium": 25}[regime]; y = 0; ylab = []; yt = []
    for key, lab in METH:
        for b, fill in ((n, True), (2 * n, False)):
            r = comp[(comp.regime == regime) & (comp.method == key) & (comp.budget == b)]
            if not len(r): continue
            r = r.iloc[0]
            ax.errorbar(r.hv_mean, y, xerr=0 if np.isnan(r.hv_ci95) else r.hv_ci95, fmt="s" if fill else "D", color="#555", mfc="#555" if fill else "white", capsize=3, ms=5)
            yt.append(y); ylab.append(f"{lab} @ {b}"); y += 1
        y += 0.4
    y += 0.4
    for prompt in sorted(runs[runs.regime == regime].prompt.unique()):
        for model in ("claude", "gemini", "gpt"):
            g = runs[(runs.regime == regime) & (runs.prompt == prompt) & (runs.model == model)]
            ax.scatter(g.hv_ref1_1, np.full(len(g), y), color=COL[model], marker=MK[prompt], s=28, alpha=.8, zorder=3)
            ci = stats.t.ppf(.975, len(g) - 1) * g.hv_ref1_1.std(ddof=1) / np.sqrt(len(g))
            ax.errorbar(g.hv_ref1_1.mean(), y, xerr=ci, fmt="o", color=COL[model], mfc=COL[model], capsize=3, ms=6, zorder=4)
            yt.append(y); ylab.append(f"{model} {prompt} @ {n}"); y += 1
        y += 0.4
    ax.set_yticks(yt); ax.set_yticklabels(ylab, fontsize=7); ax.invert_yaxis()
    ax.set_xlabel(f"hypervolume, ref 1.1 (toy evaluator, {regime}; higher is better)")
    ax.set_title(f"{regime}: N={n} filled, 2N={2*n} hollow", fontsize=9)
    ax.axvline(comp[(comp.regime == regime) & (comp.method == "random_iid_new")].hv_mean.iloc[0], color="#aaa", lw=.8, ls=":")
fig.suptitle("Squares/diamonds: 10 seeds, 95% t-CI. LLM: dots = individual reps (o named, x obfuscated), big dot + bar = mean, 95% t-CI over 3 reps. Dotted line = iid random at N.", fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_a_hv_dotplot.png", dpi=170); plt.close(fig)

# ------------------------------------------------------------------ (b) objective-space scatter
fig, axs = plt.subplots(2, 3, figsize=(13, 7.5))
for row, regime in enumerate(("easy", "medium")):
    p = PROBLEMS[regime](); p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{regime}_bounds.npy")
    front = np.load(f"{OUT}/pooled_front_{regime}.npy"); fr = front * (p.f_nadir - p.f_ideal) + p.f_ideal   # back to raw units
    d = des[des.regime == regime]
    pairs = [(0, 1, "reach_miss", "torque_Nm"), (0, 2, "reach_miss", "sag_mm"), (1, 2, "torque_Nm", "sag_mm")]
    for ax, (i, j, a, b) in zip(axs[row], pairs):
        ax.scatter(fr[:, i], fr[:, j], s=5, c="#bbbbbb", label="pooled Pareto front (provisional)", zorder=1)
        for model in COL:
            for prompt in sorted(d.prompt.unique()):
                g = d[(d.model == model) & (d.prompt == prompt)]
                ax.scatter(g[a], g[b], s=16 if MK[prompt] == "o" else 22, marker=MK[prompt], color=COL[model], alpha=.65, zorder=2,
                           label=f"{model} {prompt}" if (i, j) == (0, 1) else None, linewidths=1)
        if j > 0 and i > 0: ax.set_xscale("log")
        if j > 0: ax.set_yscale("log")
        ax.set_xlabel(a); ax.set_ylabel(b); ax.set_title(f"{regime}: {a} vs {b}")
    if row == 0: axs[row][0].legend(fontsize=6.5, loc="upper right")
fig.suptitle("Objective space (raw units, minimise all): LLM designs (all reps) vs pooled Pareto front of all saved runs", y=1.0)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_b_objective_space.png", dpi=170); plt.close(fig)

# ------------------------------------------------------------------ (c) MuJoCo gallery of best compromise designs
W, H = 520, 340
def inject(xml):
    return xml.replace("<compiler", f'<visual><global offwidth="{W}" offheight="{H}"/><headlight ambient="0.55 0.55 0.55" diffuse="0.8 0.8 0.8"/></visual><compiler', 1)

def render(pm, x):
    dec = pm.decode(x); l, w, bx = dec["lengths"], dec["widths"], dec["base_x"]
    xml = inject(mjarm.build_mjcf(l, w, bx, pm.obstacle)); m = mujoco.MjModel.from_xml_string(xml); dd = mujoco.MjData(m)
    q0 = np.zeros(m.nq); q0[0] = np.pi / 2
    best, qbest = -1, q0
    for tgt in pm.targets:                       # pose = IK solution to the farthest target this design reaches
        q, _ = pm._ev.ik(m, dd, tgt, q0)
        if q is not None and np.hypot(tgt[0] - bx, tgt[1] - 0.1) > best:
            best, qbest = np.hypot(tgt[0] - bx, tgt[1] - 0.1), q
    dd.qpos[:] = qbest; mujoco.mj_kinematics(m, dd)
    r = mujoco.Renderer(m, H, W); c = mujoco.MjvCamera(); c.lookat[:] = [0.45, 0, 0.3]; c.distance = 2.0; c.azimuth = 90; c.elevation = -8
    r.update_scene(dd, camera=c); img = r.render().copy(); r.close(); return img

specs = [("easy", "easy_named"), ("medium", "medium_named")]
fig, axs = plt.subplots(2, 3, figsize=(13, 7.6)); rows = []
for ri, (regime, prompt) in enumerate(specs):
    p = PROBLEMS[regime](); p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{regime}_bounds.npy")
    pm = mjarm.MJ_PROBLEMS[regime + "_mj"](); pm.f_ideal, pm.f_nadir = np.load(f"results/summary/v2/phase2/{regime}_mj_bounds.npy")
    for ci, model in enumerate(("claude", "gemini", "gpt")):
        g = des[(des.regime == regime) & (des.prompt == prompt) & (des.model == model)].copy()
        Fn = p.normalise(g[["reach_miss", "torque_Nm", "sag_mm"]].values)
        k = int(np.argmin(np.sqrt((np.clip(Fn, 0, None) ** 2).sum(1))))     # nearest to the ideal point (normalised, toy)
        r = g.iloc[k]; x = np.array([r[f"x{j}"] for j in range(p.n_var)])
        o = pm._ev.evaluate_detail(x); dec = p.decode(x)
        ax = axs[ri][ci]; ax.imshow(render(pm, x)); ax.axis("off")
        lens = "/".join(f"{v:.2f}" for v in dec["lengths"]); wid = "/".join(f"{v*1000:.0f}" for v in dec["widths"])
        ax.set_title(f"{model} / {prompt} rep{int(r.rep)} #{int(r.idx)}\n{dec['n_links']} links  l={lens} m  w={wid} mm  base_x={dec['base_x']:.2f}\n"
                     f"toy: miss {r.reach_miss:.2f}, {r.torque_Nm:.1f} Nm, {r.sag_mm:.2f} mm | MuJoCo: miss {o['F'][0]:.2f}, {o['F'][1]:.1f} Nm", fontsize=7.5)
        rows.append(dict(regime=regime, prompt=prompt, model=model, rep=int(r.rep), idx=int(r.idx), n_links=dec["n_links"],
                         toy_reach_miss=r.reach_miss, toy_torque=r.torque_Nm, toy_sag=r.sag_mm, mj_reach_miss=o["F"][0], mj_torque=o["F"][1], mj_valid=o["valid"],
                         selection="min Euclidean distance to ideal in normalised toy objectives, over all reps of this prompt"))
fig.suptitle("Best compromise design per model (MuJoCo render; pose = IK to the farthest reachable target; orange box = shelf obstacle in medium)", fontsize=9)
fig.tight_layout(h_pad=2.5); fig.savefig(f"{OUT}/fig_c_gallery_mujoco.png", dpi=150); plt.close(fig)
pd.DataFrame(rows).to_csv(f"{OUT}/gallery_designs.csv", index=False); print(pd.DataFrame(rows).round(3).to_string())
