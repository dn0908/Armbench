"""Freeze MuJoCo normalisation (ideal / nadir) per regime: BOUNDS_N=3000 random designs, seed BOUNDS_SEED=999 (as the toy regimes),
invalid/penalty designs excluded, ideal = (0, 0.9*min f1, 0.9*min f2), nadir = (1, 90th pct f1, 90th pct f2).
usage: python scripts/freeze_mj_bounds.py <regime>   -> configs/frozen/<regime>_bounds.npy (+ .json with invalid share)"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from robot_arm_bench.mujoco import arm, spatial, grasp
from robot_arm_bench.protocol import BOUNDS_N, BOUNDS_SEED
REG = {"easy_mj": arm.easy_mj, "medium_mj": arm.medium_mj, "spatial": spatial.spatial, "gripper": grasp.gripper}
r = sys.argv[1]; P = REG[r]()
X = P.sample(BOUNDS_N, np.random.default_rng(BOUNDS_SEED))
F = np.array([P.evaluate_one(x, seed=10_000 + i) if r == "gripper" else P.evaluate_one(x) for i, x in enumerate(X)])
ok = F[:, 1] < 399 if r != "gripper" else np.ones(len(F), bool)
G = F[ok]
b = np.array([[0.0, 0.9 * G[:, 1].min(), 0.9 * G[:, 2].min()], [1.0, np.quantile(G[:, 1], .9), np.quantile(G[:, 2], .9)]])
np.save(f"configs/frozen/{r}_bounds.npy", b)
json.dump(dict(regime=r, n=BOUNDS_N, seed=BOUNDS_SEED, invalid_share=float(1 - ok.mean()), invalid_reasons=getattr(P, "invalid_reasons", {}),
               xl=P.xl.tolist(), xu=P.xu.tolist(), ideal=b[0].tolist(), nadir=b[1].tolist()), open(f"configs/frozen/{r}_bounds.json", "w"), indent=1)
print(r, b.tolist(), "invalid", 1 - ok.mean())
