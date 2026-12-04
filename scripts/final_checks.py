"""(c) timing seed 0 vs headline seed 0 reproduction (first 200 sims: designs, objectives, HV@200 at ref 1.1) and (e) MuJoCo instability / invalid-design counts per task.
Outputs results/summary/reproduction_timing_vs_headline.csv, instability_per_task.csv."""
import glob, os, re, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
REF = REFS[PRIMARY_REF]; OUT = "results/summary"; REG = ["easy_mj", "medium_mj", "spatial", "gripper"]
METH = ["random", "sa_nsga2", "gp_bo", "pymoo_tuned", "botorch_nehvi_q1", "botorch_nehvi_q5"]
rows = []
for reg in REG:
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    for m in METH:
        a = np.load(f"results/raw/main/runs/{reg}_{m}_s0.npz"); t = np.load(f"results/raw/timing/runs/{reg}_{m}_s0.npz")
        Xa, Fa, Xt, Ft = a["X"][:200], a["F"][:200], t["X"], t["F"]
        ha, ht = hypervolume(p.normalise(Fa), REF), hypervolume(p.normalise(Ft), REF)
        rows.append(dict(regime=reg, method=m, designs_identical=bool(np.array_equal(Xa, Xt)), max_abs_dX=float(np.abs(Xa - Xt).max()), objectives_identical=bool(np.array_equal(Fa, Ft)),
                         max_abs_dF=float(np.abs(Fa - Ft).max()), n_designs_differing=int((np.abs(Xa - Xt).max(1) > 0).sum()), hv200_headline=ha, hv200_timing=ht, hv_diff=ht - ha))
R = pd.DataFrame(rows); R.to_csv(f"{OUT}/reproduction_timing_vs_headline.csv", index=False); print(R.round(4).to_string(index=False))
# instability / invalid designs
logs = [f for f in glob.glob("results/raw/**/*.txt", recursive=True) + glob.glob("results/raw/**/*.log", recursive=True)]
warn = {}
for f in logs:
    for i, l in enumerate(open(f, errors="ignore")):
        if "simulation is unstable" in l: warn[f] = warn.get(f, 0) + 1
W = pd.DataFrame([dict(file=k, n_warnings=v) for k, v in warn.items()]); W.to_csv(f"{OUT}/mujoco_unstable_warnings_by_log.csv", index=False)
inst = []
for reg in REG:
    n = ninv = 0; per = {}
    for m in METH + ["pymoo_p20"]:
        for f in glob.glob(f"results/raw/main/runs/{reg}_{m}_s[0-9].npz"):
            if not os.path.exists(f + ".re.json"): continue
            F = np.load(f)["F"]; inv = (np.abs(F - np.array([1.0, 400.0, 400.0])).max(1) < 1e-9); n += len(F); ninv += int(inv.sum()); per[m] = per.get(m, 0) + int(inv.sum())
    inst.append(dict(regime=reg, headline_sims=n, penalty_designs=ninv, penalty_share=ninv / n, frozen_invalid_share_random3000=MJ_BOUNDS[reg]["invalid_share"],
                     unstable_qacc_warnings_logged=int(sum(v for k, v in warn.items() if f"/log_gpu_{reg}" in k or f"gripper" in os.path.basename(k) and reg == "gripper")), per_method=str(per)))
I = pd.DataFrame(inst); I.to_csv(f"{OUT}/instability_per_task.csv", index=False); print(I.to_string(index=False)); print(W.to_string(index=False))
