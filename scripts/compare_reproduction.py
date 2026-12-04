"""Reproduction check: designs and objectives of the isolated timing runs (seeds 0-1, results/raw/v2_timing/runs) vs the
score runs (results/raw/v2_runs) of the same method / regime / seed. Reports bit-for-bit equality, else the first
diverging simulation and the largest difference. Writes results/summary/v2/reproduction_check.csv"""
import glob, os, sys
import numpy as np, pandas as pd
rows = []
for f in sorted(glob.glob("results/raw/v2_timing/runs/*.npz")):
    g = os.path.join("results/raw/v2_runs", os.path.basename(f))
    if not os.path.exists(g):
        continue
    a, b = np.load(f), np.load(g)
    eqX, eqF = np.array_equal(a["X"], b["X"]), np.array_equal(a["F"], b["F"])
    dX = np.abs(a["X"] - b["X"]).max(1)
    first = int(np.argmax(dX > 0)) if (dX > 0).any() else -1
    name = os.path.basename(f)[:-4]; regime, rest = name.split("_", 1); method, seed = rest.rsplit("_s", 1)
    rows.append(dict(regime=regime, method=method, seed=int(seed), X_identical=eqX, F_identical=eqF,
                     first_diverging_sim=first, max_abs_dX=float(dX.max()), max_abs_dF=float(np.abs(a["F"] - b["F"]).max())))
df = pd.DataFrame(rows); df.to_csv("results/summary/v2/reproduction_check.csv", index=False)
pd.set_option("display.width", 200); print(df.round(6).to_string(index=False))
print(f"\nidentical designs: {int(df.X_identical.sum())}/{len(df)}  identical objectives: {int(df.F_identical.sum())}/{len(df)}")
