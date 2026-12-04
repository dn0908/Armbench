"""B. fig_designs: easy_mj, seed 0, 200 sims: final Pareto fronts of BoTorch q=1, tuned GA and the best Gemini round-1+2 set (40 designs, NOT 200 sims;
best = highest HV of round 1+2 among Gemini's 6 easy_mj sets), torque vs reach_miss coloured by sag; plus MuJoCo renders (side view) of 4 arms picked from
the BoTorch q=1 front: min reach_miss, min torque, min sag, and the compromise (closest to the ideal point in frozen-normalised space).
No new optimisation: designs are re-evaluated (deterministic) / taken from the saved runs.  Saves results/summary/design_selected.json (used by arm_demo.py).
usage: OMP_NUM_THREADS=1 python scripts/design_fig.py"""
import json, os, sys, textwrap, numpy as np, pandas as pd
os.environ.setdefault("MUJOCO_GL", "glfw")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import mujoco
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from robot_arm_bench.llm_chat import parse_file
from robot_arm_bench.mujoco.arm import build_mjcf
from robot_arm_bench.problems import PROBLEMS, SHOULDER_H
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
REF = REFS[PRIMARY_REF]; A = "results/summary"; RUNS = "results/raw/main/runs"
p = get_problem("easy_mj"); b = MJ_BOUNDS["easy_mj"]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"]); src = PROBLEMS["easy"]()
hv = lambda F: hypervolume(p.normalise(F), REF)


def gemini_best():
    S = pd.read_csv("llm_study/scores/round2_scores.csv"); S = S[(S.evaluator == "mj_easy") & (S.model == "gemini")].sort_values("hv_round1plus2", ascending=False)
    r = S.iloc[0]; f = f"llm_study/replies/gemini/{r.prompt}_rep{int(r.rep)}.md"
    X = np.vstack([parse_file(f, r.prompt, src)["X"], parse_file(f.replace(".md", "_round2.md"), r.prompt, src)["X"]])
    X = np.array([p.canonical(x) for x in X]); F = p.evaluate(X)
    assert abs(hv(F) - r.hv_round1plus2) < 1e-9, (hv(F), r.hv_round1plus2)
    return X, F, f"Gemini {r.prompt} rep{int(r.rep)}, round 1+2 ({len(X)} designs, HV {hv(F):.3f})", r


def scene_geoms(sc, pos, rad, rgba):
    g = sc.geoms[sc.ngeom]; mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_SPHERE, np.array([rad, 0, 0]), np.asarray(pos, float), np.eye(3).ravel(), np.asarray(rgba, np.float32)); g.emission = 0.8; sc.ngeom += 1


def render_arm(x, W=640, H=480, pose="stretch", cam=None):
    ev = p._ev; dec = p.decode(x); l, w, bx = dec["lengths"], dec["widths"], dec["base_x"]
    m, d = ev.model(l, w, bx); g_ = m.vis.global_; g_.offwidth = max(W, 640); g_.offheight = max(H, 480)
    q_home = np.zeros(m.nq); q_home[0] = np.pi / 2; sols, reached, warm = [], [], q_home
    for t in p.targets:
        q, _ = ev.ik(m, d, t, warm); reached.append(q is not None)
        if q is not None: sols.append(q); warm = q
    reached = np.array(reached); Q = np.array(sols)
    far = Q[np.argmax([np.linalg.norm(ev.tip(m, d, q) - [bx, SHOULDER_H]) for q in Q])] if len(Q) else q_home
    d.qpos[:] = far if pose == "stretch" else q_home; mujoco.mj_forward(m, d)
    m.vis.rgba.fog[:] = [1, 1, 1, 1]
    r = mujoco.Renderer(m, H, W); r.scene.flags[mujoco.mjtRndFlag.mjRND_SKYBOX] = 0; c = mujoco.MjvCamera(); c.lookat[:] = [0.42, 0, 0.45]; c.distance = 1.35; c.azimuth = 90; c.elevation = -2
    r.update_scene(d, camera=c); r.scene.flags[mujoco.mjtRndFlag.mjRND_SKYBOX] = 0
    for t, ok in zip(p.targets, reached): scene_geoms(r.scene, [t[0], -0.12, t[1]], 0.02, [0.1, 0.65, 0.2, 1] if ok else [0.75, 0.2, 0.2, 1])
    tip = d.site_xpos[m.site("tip").id].copy(); scene_geoms(r.scene, tip + [0, -0.12, 0], 0.04, [0.95, 0.55, 0.05, 1])
    img = r.render().copy(); r.close(); img[(img.max(2) < 4)] = 245; return img, int(reached.sum())


if __name__ == "__main__":
    runs = {}
    for m_, lab in (("botorch_nehvi_q1", "BoTorch q=1 (200 sims)"), ("pymoo_tuned", "tuned GA (200 sims)")):
        d = np.load(f"{RUNS}/easy_mj_{m_}_s0.npz"); runs[lab] = (d["X"][:200], d["F"][:200])
    Xg, Fg, glab, grow = gemini_best(); runs[glab] = (Xg, Fg)
    fronts = {k: (X[nondominated_mask(F)], F[nondominated_mask(F)]) for k, (X, F) in runs.items()}
    for k, (X, F) in runs.items(): print(k, "n", len(F), "HV", round(hv(F), 4), "front", int(nondominated_mask(F).sum()))
    # pick 4 arms from the BoTorch front
    Xb, Fb = fronts["BoTorch q=1 (200 sims)"]; Fn = p.normalise(Fb)
    lex = lambda cols: int(np.lexsort(tuple(Fb[:, c] for c in cols[::-1]))[0])
    pick = {"min reach_miss": lex([0, 1]), "min torque": lex([1, 0]), "min sag": lex([2, 0]), "compromise": int(np.argmin(np.linalg.norm(Fn, axis=1)))}
    chosen = {}
    for k, i in pick.items():
        out = p._ev.evaluate_detail(Xb[i]); assert np.allclose(out["F"], Fb[i], rtol=1e-9, atol=1e-9), (k, out["F"], Fb[i])
        chosen[k] = dict(x=Xb[i].tolist(), F=Fb[i].tolist(), n_reached=out["n_reached"])
    json.dump(chosen, open(f"{A}/design_selected.json", "w"), indent=1)
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False})
    fig = plt.figure(figsize=(7.0, 6.6)); gs = fig.add_gridspec(2, 13, height_ratios=[1.1, 1], hspace=.35, wspace=.9, left=.07, right=.93, top=.84, bottom=.06)
    allF = np.vstack([F for _, F in fronts.values()]); vmin, vmax = allF[:, 2].min(), np.percentile(allF[:, 2], 95)
    ax0 = None; cols = {"BoTorch q=1 (200 sims)": "#0b3d91", "tuned GA (200 sims)": "#4d4d4d"}
    for j, (k, (X, F)) in enumerate(fronts.items()):
        ax = fig.add_subplot(gs[0, j] if j < 2 else gs[0, 2:], sharey=ax0) if False else fig.add_subplot(gs[0, [slice(0, 4), slice(4, 8), slice(8, 12)][j]])
        sc = ax.scatter(F[:, 0], F[:, 1], c=F[:, 2], cmap="viridis_r", vmin=vmin, vmax=vmax, s=22, edgecolor=cols.get(k, "#8b1a1a"), lw=.8)
        ax.set_title(textwrap.fill(f"{k}: {len(F)} non-dominated, HV {hv(runs[k][1]):.3f}".replace('Gemini easy_named rep1, round 1+2 (40 designs, HV 0.969)','Gemini (40 designs)'), 34), loc="left", fontsize=7)
        ax.set_xlabel("reach_miss"); ax.set_xlim(-0.03, 1.0); ax.set_ylim(3, 28); ax.grid(alpha=.3)
        if j == 0: ax.set_ylabel("peak torque (N·m)")
        else: ax.set_yticklabels([])
        if j == 0: sc0 = sc
    cb = fig.colorbar(sc0, cax=fig.add_subplot(gs[0, 12])); cb.set_label("tip sag (mm)")
    for i, (k, v) in enumerate(chosen.items()):
        img, nr = render_arm(np.array(v["x"])); ax = fig.add_subplot(gs[1, [slice(0, 3), slice(3, 6), slice(6, 9), slice(9, 12)][i]]); ax.imshow(img); ax.axis("off")
        ax.set_title(textwrap.fill(f"{k}: miss {v['F'][0]:.2f}, {v['F'][1]:.1f} N·m, {v['F'][2]:.2f} mm", 30), fontsize=7, loc="left")
    hb, hg, hga = (hv(runs[k][1]) for k in ("BoTorch q=1 (200 sims)", glab, "tuned GA (200 sims)"))
    rel = "beats" if hg > hga else "trails"
    fig.text(.01, .995, textwrap.fill(f"On easy_mj a 40-design Gemini set {rel} the tuned GA's 200-sim front but trails BoTorch q=1 (HV {hg:.3f} vs GA {hga:.3f}, BoTorch {hb:.3f}); "
             f"BoTorch's full-reach arm needs {chosen['min reach_miss']['F'][1]:.1f} N·m and sags {chosen['min reach_miss']['F'][2]:.1f} mm; the compromise arm misses {100*chosen['compromise']['F'][0]:.0f}% of targets at {chosen['compromise']['F'][1]:.1f} N·m", 98), fontsize=8, weight="bold", va="top")
    fig.text(.01, .008, "Renders: side view, arm stretched to its farthest reached target; green = reached target, red = missed, orange = 1 kg payload. Seed 0.", fontsize=6.5, va="bottom")
    fig.savefig(f"{A}/figs/fig_designs.png", dpi=300); fig.savefig(f"{A}/figs/fig_designs.pdf"); print("saved", {k: np.round(v["F"], 3).tolist() for k, v in chosen.items()})
    json.dump(dict(gemini=glab), open(f"{A}/design_gemini_choice.json", "w"))
