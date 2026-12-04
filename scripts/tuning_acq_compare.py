"""EHVI vs NEHVI on TUNING seeds 100-104 (HV@200, ref 1.1, protocol normalisation), per regime and q.
Writes results/summary/v2/tuning_acq_compare.csv. Tuning seeds only; no test seed is read."""
import os, sys, json
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, pandas as pd
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.problems import PROBLEMS
from robot_arm_bench.protocol import REFS, PRIMARY_REF, TUNING_SEEDS
rows = []
for r in sys.argv[1:] or ["easy", "medium"]:
    p = PROBLEMS[r](); p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{r}_bounds.npy")
    for q in (1, 5):
        res = {}
        for acq in ("ehvi", "nehvi"):
            hv = []
            for s in TUNING_SEEDS:
                f = f"results/raw/v2_runs/{r}_botorch_{acq}_q{q}_s{s}.npz"
                if os.path.exists(f + ".re.json"):
                    F = np.load(f)["F"]; hv.append(hypervolume(p.normalise(F), REFS[PRIMARY_REF]))
            res[acq] = np.array(hv)
        if all(len(v) for v in res.values()):
            rows.append(dict(regime=r, q=q, n_seeds=len(res["ehvi"]), hv_ehvi=res["ehvi"].mean(), sd_ehvi=res["ehvi"].std(ddof=1),
                             hv_nehvi=res["nehvi"].mean(), sd_nehvi=res["nehvi"].std(ddof=1),
                             diff_nehvi_minus_ehvi=res["nehvi"].mean() - res["ehvi"].mean(),
                             nehvi_better_in_seeds=int((res["nehvi"][:len(res["ehvi"])] > res["ehvi"]).sum()) if len(res["nehvi"]) == len(res["ehvi"]) else -1))
D = pd.DataFrame(rows); D.to_csv("results/summary/v2/tuning_acq_compare.csv", index=False); print(D.round(4).to_string(index=False))
