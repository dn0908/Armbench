"""Phase-2 item 1: bounds check for the MuJoCo regimes. Random sample + NSGA-II (pymoo) on each regime, pooled Pareto set,
share of Pareto designs within 2% of each design-variable bound (active variables only). Writes
results/summary/v2/phase2/bounds_check_<tag>.csv.  usage: python scripts/bounds_check.py <regime> <tag> [n_random] [nsga_budget]"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, pandas as pd
from robot_arm_bench.hv import nondominated_mask
from robot_arm_bench.mujoco import arm, spatial, grasp
from methods.lib import pymoo_nsga2

REG = {"easy_mj": arm.easy_mj, "medium_mj": arm.medium_mj, "spatial": spatial.spatial, "gripper": grasp.gripper}
regime, tag = sys.argv[1], sys.argv[2]
n_rand = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
budget = int(sys.argv[4]) if len(sys.argv) > 4 else 300
P = REG[regime]()
rng = np.random.default_rng(7)
Xr = P.sample(n_rand, rng); Fr = P.evaluate(Xr)
valid = Fr[:, 1] < 399 if regime != "gripper" else np.ones(len(Fr), bool)
good = Fr[valid]
P.f_ideal = np.array([0.0, 0.9 * good[:, 1].min(), 0.9 * good[:, 2].min()]); P.f_nadir = np.array([1.0, np.quantile(good[:, 1], .9), np.quantile(good[:, 2], .9)])
Xs, Fs = [Xr[valid]], [good]
for s in (1, 2):
    r = pymoo_nsga2(P, budget, s, pop=20)
    Xn, Fn = np.asarray(r["X"]), np.asarray(r["F"]); v = Fn[:, 1] < 399 if regime != "gripper" else np.ones(len(Fn), bool)
    Xs.append(Xn[v]); Fs.append(Fn[v])
X, F = np.vstack(Xs), np.vstack(Fs)
nd = nondominated_mask(F); Xp = X[nd]
rows = []
span = P.xu - P.xl
for j, name in enumerate(P.var_names):
    act = np.ones(len(Xp), bool)
    if P.variable_links and hasattr(P, "inactive_cols"):
        for i, x in enumerate(Xp):
            if j in P.inactive_cols(int(round(x[0]))): act[i] = False
    if act.sum() == 0: continue
    u = (Xp[act, j] - P.xl[j]) / span[j]
    rows.append(dict(regime=regime, var=name, lo=P.xl[j], hi=P.xu[j], n_pareto=int(act.sum()),
                     frac_near_lo=float((u < 0.02).mean()), frac_near_hi=float((u > 0.98).mean())))
D = pd.DataFrame(rows); D["flag"] = (D.frac_near_lo > 0.2) | (D.frac_near_hi > 0.2)
out = f"results/summary/v2/phase2/bounds_check_{regime}_{tag}.csv"; D.to_csv(out, index=False)
inv = getattr(P, "invalid_reasons", {})
meta = dict(regime=regime, tag=tag, n_random=n_rand, n_valid=int(valid.sum()), invalid_share=1 - valid.mean(), invalid_reasons=inv,
            n_pareto=int(nd.sum()), nadir_torque=float(P.f_nadir[1]), nadir_sag=float(P.f_nadir[2]))
json.dump(meta, open(out.replace(".csv", ".json"), "w"), default=str)
pd.set_option("display.width", 200); print(meta); print(D.round(3).to_string(index=False))
