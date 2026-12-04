"""C5 'LLM designs as warm start' (no API, no chats): on easy_mj, BoTorch qLogNEHVI q=1 and SA-NSGA-II start from
each LLM chat run's round-1 easy_named designs (20, repaired as in robot_arm_bench/llm_study/replies.py) instead of the shared LHS start (20).
One run per (model, chat rep): seed = rep-1, 200 sims. LHS controls = C1 headline runs (same seeds 0-2, same n0=20):
results/raw/main/runs/easy_mj_{botorch_nehvi_q1,sa_nsga2}_s{0,1,2}.npz.  Resume-safe (skips existing npz).
usage: BENCH_BO_DEVICE=cpu OMP_NUM_THREADS=1 python scripts/llm_warmstart.py [--workers 2]"""
import argparse, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import methods.base as M, methods.lib as ML
from robot_arm_bench.instances import get_problem
from robot_arm_bench.llm_chat import parse_file
from robot_arm_bench.problems import PROBLEMS
from robot_arm_bench.protocol import MJ_BOUNDS

REG = os.environ.get("WS_REGIME", "easy_mj"); TOY = REG.replace("_mj", ""); NSTART = 20 if REG == "easy_mj" else 25
OUT = "results/raw/llm_warmstart" + ("" if REG == "easy_mj" else "_" + TOY); BUDGET = int(os.environ.get("WS_BUDGET", 200))
MODELS = ["claude", "gpt", "gemini"]; REPS = [1, 2, 3]
JOBS = [(m, r, meth) for m in MODELS for r in REPS for meth in (("botorch_nehvi_q1", "sa_nsga2") if REG == "easy_mj" else ("sa_nsga2",))]


def run(job):
    model, rep, meth = job
    f = f"{OUT}/{model}_rep{rep}_{meth}.npz"
    if os.path.exists(f) or os.path.exists(f + ".lock"):
        return f, "skip"
    try:
        os.close(os.open(f + ".lock", os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return f, "skip"
    p = get_problem(REG)
    b = MJ_BOUNDS[REG]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    X0 = parse_file(f"llm_study/replies/{model}/{TOY}_named_rep{rep}.md", f"{TOY}_named", PROBLEMS[TOY]())["X"]
    assert len(X0) == NSTART
    X0 = np.array([p.canonical(x) for x in X0])
    for mod in (M, ML):
        mod.initial_design = lambda problem, seed, n0=None, _X0=X0: _X0        # warm start = the LLM's 20 designs
    t = time.perf_counter()
    res = (ML.LIB_METHODS if meth.startswith("botorch") else M.METHODS)[meth](p, BUDGET, rep - 1)
    np.savez_compressed(f, X=res["X"], F=res["F"], seconds=time.perf_counter() - t)
    os.remove(f + ".lock")
    return f, "done"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=2); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(a.workers) as pool:
        for f, s in pool.imap_unordered(run, JOBS):
            print(s, f, flush=True)
    open(f"{OUT}/DONE", "w").write("ok")
