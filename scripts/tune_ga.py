"""Tune the NSGA-II baseline (notes item 4: a tuned GA is the strong simple
baseline). Grid search on TUNING_SEEDS only; the best config per regime is
written to results/<regime>_ga_tuned.json and then evaluated on TEST_SEEDS by
run_benchmark.py as `nsga2_tuned`. Tuning cost (in sims) is reported so the
tuned GA's advantage can be judged against it.

usage: python scripts/tune_ga.py --regime easy --budget 200
"""
from __future__ import annotations

import argparse
import functools
import itertools
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.hv import hypervolume  # noqa: E402
from methods.base import nsga2  # noqa: E402
from methods.lib import pymoo_nsga2  # noqa: E402
from robot_arm_bench.instances import get_problem  # noqa: E402
from robot_arm_bench.protocol import PRIMARY_REF, REFS, TUNING_SEEDS  # noqa: E402

GRID = {"pop": [10, 20, 40], "eta_c": [5.0, 20.0], "eta_m": [5.0, 20.0], "pm_mult": [1.0, 3.0]}


IMPLS = {"numpy": (nsga2, "ga"), "pymoo": (pymoo_nsga2, "pymoo_ga")}
# pymoo only: bound handling is part of the grid (bounded = pymoo default operators, clip = unbounded SBX + clip)
PYMOO_EXTRA = {"bound_mode": ["bounded", "clip"]}


def job(args, regime, budget, out, impl):
    cfg, seed = args
    p = get_problem(regime)
    p.f_ideal, p.f_nadir = np.load(os.path.join(out, f"{regime}_bounds.npy"))
    r = IMPLS[impl][0](p, budget, seed, **cfg)
    return {**cfg, "seed": seed, "hv": hypervolume(p.normalise(r["F"]), REFS[PRIMARY_REF])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regime", default="easy", )
    ap.add_argument("--budget", type=int, default=200)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--out", default="results")
    ap.add_argument("--impl", default="numpy", choices=list(IMPLS))
    a = ap.parse_args()
    grid = {**GRID, **(PYMOO_EXTRA if a.impl == "pymoo" else {})}
    cfgs = [dict(zip(grid, v)) for v in itertools.product(*grid.values())]
    jobs = [(c, s) for c in cfgs for s in TUNING_SEEDS]
    with Pool(a.workers) as pool:
        rows = pool.map(functools.partial(job, regime=a.regime, budget=a.budget, out=a.out, impl=a.impl), jobs)
    df = pd.DataFrame(rows)
    agg = df.groupby(list(grid)).hv.agg(["mean", "std"]).reset_index().sort_values("mean", ascending=False)
    df.to_csv(os.path.join(a.out, f"{a.regime}_{IMPLS[a.impl][1]}_tuning.csv"), index=False)
    best = {k: (int(v) if k == "pop" else (v if k == "bound_mode" else float(v))) for k, v in agg.iloc[0][list(grid)].items()}
    best["tuning_sims"] = len(jobs) * a.budget
    best["tuning_hv_mean"] = float(agg.iloc[0]["mean"])
    with open(os.path.join(a.out, f"{a.regime}_{IMPLS[a.impl][1]}_tuned.json"), "w") as f:
        json.dump(best, f, indent=2)
    print(agg.head(6).round(3).to_string(index=False))
    print("default (pop 20, eta 15/20, pm 1) is not in the grid; see benchmark nsga2_p20")
    print("best:", best)


if __name__ == "__main__":
    main()
