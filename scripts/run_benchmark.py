"""Budget-matched benchmark: every method x seed gets exactly `budget` true
simulations. Writes one row per (regime, method, seed, sims_used) to
results/<regime>_curves.csv, and a surrogate re-evaluation row per run to
results/<regime>_reeval.csv.

usage: python scripts/run_benchmark.py --regime easy --budget 200 --seeds 10 --workers 2
"""
from __future__ import annotations

import argparse
import functools
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.hv import hypervolume, nondominated_mask  # noqa: E402
from methods.base import METHODS, nsga2_on_function, fast_nondominated_sort, to_u, to_x  # noqa: E402
from robot_arm_bench.evaluator import SimBudget  # noqa: E402
from methods.lib import LIB_METHODS  # noqa: E402
from robot_arm_bench.problems import PROBLEMS as _TOY  # noqa: E402
from robot_arm_bench.mujoco import arm as _mjarm, spatial as _mjsp, grasp as _mjgr  # noqa: E402
# toy regimes (frozen Phase-1 protocol) + MuJoCo regimes (bounds/normalisation frozen 2026-11-20, configs/frozen/)
PROBLEMS = {**_TOY, "easy_mj": _mjarm.easy_mj, "medium_mj": _mjarm.medium_mj, "spatial": _mjsp.spatial,
            "gripper": _mjgr.gripper, "gripper_slow": _mjgr.gripper_slow}
FROZEN_BOUNDS = {"easy_mj": "easy_mj", "medium_mj": "medium_mj", "spatial": "spatial", "gripper": "gripper", "gripper_slow": "gripper"}
from robot_arm_bench.instances import get_problem, split as split_regime  # noqa: E402
from robot_arm_bench.surrogates import GP, MultiSurrogate  # noqa: E402
from robot_arm_bench.protocol import PRIMARY_REF, REFS  # noqa: E402

REF = REFS[PRIMARY_REF]

VARIANTS = {
    "random": ("random", {}),
    "nsga2_p10": ("nsga2", {"pop": 10}),
    "nsga2_p20": ("nsga2", {"pop": 20}),
    "nsga2_p50": ("nsga2", {"pop": 50}),
    "gp_bo": ("gp_bo", {}),
    "sa_nsga2": ("sa_nsga2", {}),
    "nsga2_tuned": ("nsga2", None),   # config read from <out>/<regime>_ga_tuned.json
    # library implementations (final numbers); numpy ones above are cross-checks
    "pymoo_p20": ("pymoo_nsga2", {"pop": 20}),
    "pymoo_tuned": ("pymoo_nsga2", None),   # config read from <out>/<regime>_pymoo_ga_tuned.json
    # MAIN BoTorch method (deterministic regimes): qLogEHVI; q=1 and q=5. Standard acquisition settings.
    "botorch_ehvi_q1": ("botorch_ehvi_q1", {}),
    "botorch_ehvi_q5": ("botorch_ehvi_q5", {}),
    # ablation (medium, 5 seeds): relaxed n_links handling = scored point != simulated design
    "botorch_relaxed_q1": ("botorch_relaxed_q1", {}),
    # extra, easy only (reserved for the noisy R4 regime): qLogNEHVI. Easy runs used 8 restarts / 128 raw / 64 MC.
    "botorch_nehvi_q1": ("botorch_nehvi_q1", {}),
    "botorch_nehvi_q5": ("botorch_nehvi_q5", {}),
    # 2026-11-30 extra (spatial, seeds 0-4, 200 sims): objective GPs on valid designs + feasibility GP as constraint (methods/feas.py)
    "botorch_nehvi_q1_feas": ("botorch_nehvi_q1_feas", {}),
    "botorch_nehvi_q1_validonly": ("botorch_nehvi_q1_validonly", {}),
    "botorch_nehvi_q1_tr_feas": ("botorch_nehvi_q1_tr_feas", {}),
    # 2026-11-20 warm start of GP hyper-parameters from the previous iteration (500-sim headline runs; see DEVIATIONS.md)
    "botorch_nehvi_q1_ws": ("botorch_nehvi_q1", {"warm_start": True}),
    "botorch_nehvi_q5_ws": ("botorch_nehvi_q5", {"warm_start": True}),
    # ablation: log of torque / sag inside the surrogate
    "gp_bo_log": ("gp_bo", {"log_transform": True}),
    "sa_nsga2_log": ("sa_nsga2", {"log_transform": True}),
}
ALL_METHODS = {**METHODS, **LIB_METHODS}
# user methods: --plugin path/to/file.py (module-level dict METHODS = {name: fn(problem, budget, seed, **kw) -> SimBudget.result()}); exported via env so spawned workers also load it
def _load_plugins(paths):
    import importlib.util
    for pth in [x for x in paths.split(os.pathsep) if x]:
        spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(pth))[0], pth); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for name, fn in mod.METHODS.items(): ALL_METHODS[name] = fn; VARIANTS[name] = (name, {})
_load_plugins(os.environ.get("BENCH_PLUGINS", ""))
# default: everything except the nehvi extra
DEFAULT_METHODS = ",".join(k for k in VARIANTS if "nehvi" not in k and "relaxed" not in k)
TUNED_FILE = {"nsga2_tuned": "ga_tuned.json", "pymoo_tuned": "pymoo_ga_tuned.json"}


class Clock:
    """Wraps problem.evaluate to timestamp every true simulation (notes item 3).
    elapsed[k] = wall-clock from method start until simulation k finished,
    including all surrogate / acquisition compute before it.
    sim_time[k] = time spent inside the simulator for simulation k."""

    def __init__(self, problem):
        self.p, self.t0 = problem, time.perf_counter()
        self.elapsed, self.sim_time = [], []
        self._orig = problem.evaluate_one
        problem.evaluate = self.evaluate

    def evaluate(self, X):
        out = []
        for x in np.atleast_2d(X):
            t = time.perf_counter()
            out.append(self._orig(x))
            now = time.perf_counter()
            self.sim_time.append(now - t)
            self.elapsed.append(now - self.t0)
        return np.array(out)


def hv_curve(problem, F, every=5):
    Fn = problem.normalise(F)
    steps = list(range(every, len(F) + 1, every))
    return steps, {name: [hypervolume(Fn[:k], ref) for k in steps] for name, ref in REFS.items()}


def reevaluation_gap(problem, X, F, seed, own_surrogate=None, n_front=30):
    """Fit a surrogate on all simulated data, search it, then re-simulate the
    designs it believes are Pareto-optimal. Gap = predicted vs true HV.
    Fixed analysis step: sklearn GP (columns without prefix). If the method has its own
    surrogate (meta["own_surrogate"]), the same analysis is repeated with it (prefix own_)."""
    d = problem.n_var
    U = to_u(problem, X)

    def gap(sur, tag, rseed):
        rng = np.random.default_rng(rseed)
        Uf, Ff, rank = nsga2_on_function(lambda Z: sur.predict(to_u(problem, to_x(problem, Z)))[0],
                                         d, 80, 60, rng, init=U[fast_nondominated_sort(F) == 0])
        Uf, Ff = Uf[rank == 0], Ff[rank == 0]
        if len(Uf) > n_front:
            idx = rng.choice(len(Uf), n_front, replace=False)
            Uf, Ff = Uf[idx], Ff[idx]
        F_true = problem.evaluate(to_x(problem, Uf))
        hv_pred = hypervolume(problem.normalise(Ff), REF)
        hv_true = hypervolume(problem.normalise(F_true), REF)
        out = {"hv_pred": hv_pred, "hv_true": hv_true, "ratio": hv_true / max(hv_pred, 1e-12),
               "front_still_nd": float(nondominated_mask(F_true).mean())}
        out.update({f"ratio_{n}": hypervolume(problem.normalise(F_true), r) /
                    max(hypervolume(problem.normalise(Ff), r), 1e-12) for n, r in REFS.items()})
        rel_err = np.abs(Ff - F_true) / (problem.f_nadir - problem.f_ideal)
        out.update({"nmae_reach": rel_err[:, 0].mean(), "nmae_torque": rel_err[:, 1].mean(),
                    "nmae_sag": rel_err[:, 2].mean()})
        return {tag + k: v for k, v in out.items()}

    sur = MultiSurrogate(lambda: GP(d, refit_every=1, seed=seed), problem.n_obj).fit(U, F)
    res = gap(sur, "", seed + 10_000)
    res["hv_data"] = hypervolume(problem.normalise(F), REF)
    if own_surrogate is not None:
        res.update(gap(own_surrogate(U, F), "own_", seed + 20_000))
    return res


def one_run(job, regime, budget, outdir):
    variant, seed = job
    problem = get_problem(regime)
    problem.f_ideal, problem.f_nadir = np.load(os.path.join(outdir, f"{regime}_bounds.npy"))
    run_file = os.path.join(outdir, "runs", f"{regime}_{variant}_s{seed}.npz")
    if os.path.exists(run_file + ".curve.csv") and os.path.exists(run_file + ".re.json"):   # resume
        with open(run_file + ".re.json") as f:
            return pd.read_csv(run_file + ".curve.csv"), json.load(f)
    lock = run_file + ".lock"      # two queues (GPU / CPU) may share a job list: first to start wins
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        # scheduler hand-over (2026-11-24): a lock whose content is 'reserved' may be taken by the scheduler's own launch only
        try:
            ok = bool(os.environ.get("BENCH_TAKE_RESERVED")) and open(lock).read().strip() == "reserved"
        except OSError:
            ok = False
        if not ok:
            return None
        with open(lock, "w") as fh:
            fh.write("running")
    base, kw = VARIANTS[variant]
    if kw is None:
        _tf = os.path.join(outdir, f"{split_regime(regime)[0]}_{TUNED_FILE[variant]}")
        if not os.path.exists(_tf): _tf = os.path.join("configs", "tuned_ga", f"{split_regime(regime)[0]}_{TUNED_FILE[variant]}")      # shipped tuned configs
        with open(_tf) as f:   # tuned once per regime (headline instance, tuning seeds)
            cfg = json.load(f)
        kw = {k: cfg[k] for k in ("pop", "eta_c", "eta_m", "pm_mult", "bound_mode") if k in cfg}
    SimBudget.progress_dir = os.path.join(outdir, "progress")
    SimBudget.progress_tag = f"{regime}_{variant}_s{seed}"
    SimBudget.ckpt_path = run_file + ".partial.npz"      # partial checkpoint every 25 sims (stopped runs still give a curve)
    clock = Clock(problem)
    res = ALL_METHODS[base](problem, budget, seed, **kw)
    elapsed = np.array(clock.elapsed[:budget])
    sim_time = np.array(clock.sim_time[:budget])
    del problem.evaluate            # restore the class method (drops the clock)
    np.savez_compressed(run_file,
                        X=res["X"], F=res["F"], elapsed=elapsed, sim_time=sim_time,
                        **{k: v for k, v in res["meta"].items() if isinstance(v, np.ndarray)})
    steps, hvs = hv_curve(problem, res["F"])
    idx = np.array(steps) - 1
    overhead = elapsed - np.cumsum(sim_time)        # method compute only
    curve = pd.DataFrame({"regime": regime, "method": variant, "seed": seed, "sims": steps,
                          "hv": hvs[PRIMARY_REF], **{f"hv_{n}": v for n, v in hvs.items()},
                          "wall_s": elapsed[idx], "overhead_s": overhead[idx],
                          "sim_s": np.cumsum(sim_time)[idx]})
    re = reevaluation_gap(problem, res["X"], res["F"], seed, res["meta"].get("own_surrogate"))
    re["n_dup"] = res["meta"].get("n_dup", 0)
    re["n_acq_fail"] = res["meta"].get("n_acq_fail", 0)
    for k in ("n_fit_fail", "n_fit_recovered", "n_acq_pool", "n_dup_cap_pool", "n_dup_retry", "n_random_fallback"):
        if k in res["meta"]:                       # BoTorch fallback counters (every recovery is counted per run)
            re[k] = res["meta"][k]
    re.update({"regime": regime, "method": variant, "seed": seed})
    curve.to_csv(run_file + ".curve.csv", index=False)
    with open(run_file + ".re.json", "w") as f:
        json.dump({k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in re.items()}, f)
    print(f"{regime:6s} {variant:11s} seed {seed:2d}  HV {hvs[PRIMARY_REF][-1]:.3f}  "
          f"reeval {re['ratio']:.2f}  {elapsed[-1]:.1f}s", flush=True)
    return curve, re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regime", default="easy", help="easy|medium|easy_mj|medium_mj|spatial|gripper|gripper_slow, optionally -i<k> (instance k)")
    ap.add_argument("--budget", type=int, default=200)
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--methods", default=DEFAULT_METHODS)
    ap.add_argument("--seed-list", default="", help="explicit seeds (e.g. 9,8,7), overrides --seeds")
    ap.add_argument("--tag", default="", help="suffix for the combined csv names (e.g. _relaxed for the ablation)")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--out", default="results")
    ap.add_argument("--plugin", default="", help="python file defining METHODS = {name: fn}; then pass the name in --methods")
    a = ap.parse_args()
    if a.plugin:
        os.environ["BENCH_PLUGINS"] = os.pathsep.join(filter(None, [os.environ.get("BENCH_PLUGINS", ""), os.path.abspath(a.plugin)])); _load_plugins(os.path.abspath(a.plugin))
    os.makedirs(os.path.join(a.out, "runs"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "progress"), exist_ok=True)

    bounds_file = os.path.join(a.out, f"{a.regime}_bounds.npy")
    base_reg = split_regime(a.regime)[0]
    if not os.path.exists(bounds_file) and base_reg in FROZEN_BOUNDS:     # frozen MuJoCo normalisation (per regime, all instances)
        import shutil
        shutil.copy(f"configs/frozen/{FROZEN_BOUNDS[base_reg]}_bounds.npy", bounds_file)
    if not os.path.exists(bounds_file):   # protocol bounds: copy results/<regime>_bounds.npy to keep them identical
        p = get_problem(a.regime)
        np.save(bounds_file, np.stack(p.calibrate_bounds()))

    # interleave expensive and cheap jobs: round-robin over methods (seed-major), so slow BoTorch runs
    # are spread through the queue instead of occupying all workers first
    methods = a.methods.split(",")
    seeds = [int(x) for x in a.seed_list.split(",")] if a.seed_list else list(range(a.seeds))
    allj = [(m, s) for s in seeds for m in methods]
    exp = [j for j in allj if "botorch" in j[0]]
    cheap = [j for j in allj if "botorch" not in j[0]]
    jobs, ratio = [], max(1, round(len(cheap) / max(len(exp), 1)))
    while exp or cheap:
        if exp:
            jobs.append(exp.pop(0))
        jobs.extend(cheap[:ratio]); cheap = cheap[ratio:]
    fn = functools.partial(one_run, regime=a.regime, budget=a.budget, outdir=a.out)
    import multiprocessing as mp
    ctx = mp.get_context("spawn")      # CUDA (BoTorch on GPU) cannot be used in forked workers
    with ctx.Pool(a.workers, maxtasksperchild=1) as pool:
        out = pool.map(fn, jobs, chunksize=1)
    out = [o for o in out if o is not None]       # None = job owned by another queue (lock file)
    pd.concat([c for c, _ in out]).to_csv(os.path.join(a.out, f"{a.regime}_curves{a.tag}.csv"), index=False)
    pd.DataFrame([r for _, r in out]).to_csv(os.path.join(a.out, f"{a.regime}_reeval{a.tag}.csv"), index=False)


if __name__ == "__main__":
    main()
