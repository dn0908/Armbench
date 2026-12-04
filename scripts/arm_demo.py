"""C. arm_demo.mp4 (1280x720, 30 fps, ~25 s): the compromise arm of fig_designs (BoTorch q=1, easy_mj, seed 0, 200 sims) following the evaluator's scripted
min-jerk tour home -> reached targets (greedy nearest-neighbour order) -> home at the evaluator's real speed (1 s per segment), 1 kg payload at the tip.
Kinematic playback (qpos set along the path, as in the evaluator); the HUD torque is mj_inverse along the same path (constraints disabled), i.e. the same
quantity as the torque objective.  No optimisation.  usage: OMP_NUM_THREADS=1 python scripts/arm_demo.py"""
import glob, json, os, subprocess, sys, numpy as np
os.environ.setdefault("MUJOCO_GL", "glfw")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.dirname(__file__))
import mujoco
from PIL import Image, ImageDraw, ImageFont
from design_fig import p, scene_geoms
from robot_arm_bench.mujoco.arm import SEG_T
from robot_arm_bench.problems import SHOULDER_H
A = "results/summary"; OUT = f"{A}/for_report2/arm_demo.mp4"; W, H, FPS = 1280, 720, 30
sel = json.load(open(f"{A}/design_selected.json"))["compromise"]; x = np.array(sel["x"]); ev = p._ev; dec = p.decode(x)
l, w, bx = dec["lengths"], dec["widths"], dec["base_x"]; m, d = ev.model(l, w, bx); di = mujoco.MjData(m)
g_ = m.vis.global_; g_.offwidth, g_.offheight = W, H; m.vis.rgba.fog[:] = [1, 1, 1, 1]
q_home = np.zeros(m.nq); q_home[0] = np.pi / 2; sols, ok, warm = [], [], q_home
for t in p.targets:
    q, _ = ev.ik(m, d, t, warm); ok.append(q is not None)
    if q is not None: sols.append(q); warm = q
ok = np.array(ok); ridx = np.where(ok)[0]; Q = np.array(sols); n = len(Q)
order, cur, rest = [], q_home, list(range(n))
while rest:
    k = min(rest, key=lambda i: float(np.linalg.norm(Q[i] - cur))); order.append(k); rest.remove(k); cur = Q[k]
wps = [q_home] + [Q[k] for k in order] + [q_home]; tgt_of_seg = [ridx[k] for k in order]
spf = int(round(SEG_T * FPS)); hold = FPS; tot = hold + spf * len(wps[1:]) + hold; print("reached", n, "of", len(ok), "frames", tot, "seconds", tot / FPS)
mode = lambda t: 10 * t ** 3 - 15 * t ** 4 + 6 * t ** 5
fl = m.opt.disableflags; peak = 0.0; reached_set = set(); trail = []
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24); fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
except Exception: font = fs = ImageFont.load_default()
import shutil; ff = shutil.which("ffmpeg") or sys.exit("arm_demo.py needs ffmpeg on PATH")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
pr = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", OUT], stdin=subprocess.PIPE)
r = mujoco.Renderer(m, H, W); cam = mujoco.MjvCamera(); cam.lookat[:] = [0.45, 0, 0.5]; cam.distance = 1.45; cam.azimuth = 90; cam.elevation = -2
tau_now = 0.0
for f in range(tot):
    if f < hold: q, qd, qdd = wps[0], 0 * wps[0], 0 * wps[0]; seg = -1; u = 0; j = 0
    elif f >= hold + spf * (len(wps) - 1): q, qd, qdd = wps[-1], 0 * wps[0], 0 * wps[0]; seg = len(wps) - 2; u = 1; j = spf
    else:
        k = f - hold; seg, j = divmod(k, spf); u = j / spf; a, b = wps[seg], wps[seg + 1]; dq = b - a
        s = mode(u); sd = (30 * u ** 2 - 60 * u ** 3 + 30 * u ** 4) / SEG_T; sdd = (60 * u - 180 * u ** 2 + 120 * u ** 3) / SEG_T ** 2
        q, qd, qdd = a + dq * s, dq * sd, dq * sdd
    if seg >= 0 and seg < len(tgt_of_seg) and j >= spf - 1: reached_set.add(tgt_of_seg[seg])
    di.qpos[:] = q; di.qvel[:] = qd; di.qacc[:] = qdd; m.opt.disableflags = fl | int(mujoco.mjtDisableBit.mjDSBL_CONSTRAINT)
    mujoco.mj_inverse(m, di); tau_now = float(np.abs(di.qfrc_inverse).max()); m.opt.disableflags = fl; peak = max(peak, tau_now)
    d.qpos[:] = q; mujoco.mj_forward(m, d); tip = d.site_xpos[m.site("tip").id].copy(); trail.append(tip.copy()); trail = trail[-14:]
    r.update_scene(d, camera=cam); r.scene.flags[mujoco.mjtRndFlag.mjRND_SKYBOX] = 0
    for ti, t in enumerate(p.targets):
        col = [0.75, 0.2, 0.2, 1] if not ok[ti] else ([0.1, 0.7, 0.25, 1] if ti in reached_set else [0.35, 0.55, 0.9, 1])
        scene_geoms(r.scene, [t[0], -0.045, t[1]], 0.016 if ti in reached_set else 0.013, col)
    for i, tp in enumerate(trail[:-1]): scene_geoms(r.scene, tp + [0, -0.045, 0], 0.004 + 0.002 * i / 14, [0.95, 0.55, 0.05, 0.5])
    scene_geoms(r.scene, tip + [0, -0.045, 0], 0.04, [0.95, 0.55, 0.05, 1])
    img = r.render().copy(); img[img.max(2) < 4] = 245
    im = Image.fromarray(img); dr = ImageDraw.Draw(im)
    dr.text((24, 18), "easy_mj arm: BoTorch q=1 compromise design (seed 0, 200 sims)", fill=(20, 20, 20), font=font)
    dr.text((24, 54), f"reaches {n}/{len(ok)} targets | 1 kg payload | real speed, 1 s per segment", fill=(60, 60, 60), font=fs)
    dr.text((24, 84), f"targets visited: {len(reached_set)}/{n}   |   peak joint torque now {tau_now:5.1f} N·m, tour peak so far {peak:5.1f} N·m", fill=(20, 20, 20), font=fs)
    dr.text((24, H - 34), "blue = target to visit, green = visited, red = not reachable by this arm, orange = payload", fill=(235, 235, 235), font=fs)
    pr.stdin.write(np.asarray(im).tobytes())
pr.stdin.close(); pr.wait(); r.close(); print("final tour peak", peak, "evaluator torque", sel["F"][1])
