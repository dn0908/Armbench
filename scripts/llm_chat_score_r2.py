"""C5 round-2 scoring with controls (CPU only, single process; run with nice).
Per (evaluator, prompt, model, rep): HV@ref1.1 of round 1 (N designs), round 2 alone, round 1+2 (2N), and the CONTROL round 1 + N random designs
(mean over K random draws from a shared random pool of the same evaluator).  Feedback effect = HV(r1+r2) - HV(r1+random).
Novelty of round 2: share within 0.05 (max abs diff, unit-normalised design space) of a round-1 design; share of round-2 designs that are
non-dominated in the run's own r1+r2 set.  Conventional methods at the same budget (N and 2N), seeds 0-9, from the raw runs (prefix of F),
LHS recomputed from initial_design.  Statistics with n=3 per cell are DESCRIPTIVE (t-CI df=2 shown, not a test); pooled sign/Wilcoxon exploratory.
usage: OMP_NUM_THREADS=1 nice -n 19 python scripts/llm_study/replies_score_r2.py"""
import glob, os, re, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.evaluator import initial_design
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from robot_arm_bench.llm_chat import parse_file
from robot_arm_bench.problems import PROBLEMS
from robot_arm_bench.protocol import MJ_BOUNDS, PRIMARY_REF, REFS, TEST_SEEDS

OUT = "llm_study/scores"; REF = REFS[PRIMARY_REF]; K, POOL = 30, 600
EVALS = {"toy_easy": ("easy", "easy", "results/raw/v2_runs"), "toy_medium": ("medium", "medium", "results/raw/v2_runs"),
         "mj_easy": ("easy_mj", "easy", "results/raw/main/runs"), "mj_medium": ("medium_mj", "medium", "results/raw/main/runs")}
PROMPTS = {"easy": ["easy_named", "easy_obfuscated"], "medium": ["medium_named"]}
N = {"easy": 20, "medium": 25}
CONV = ["botorch_nehvi_q1", "sa_nsga2", "pymoo_tuned", "random"]


def problem(name, fam):
    if name in MJ_BOUNDS:
        p = get_problem(name); b = MJ_BOUNDS[name]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    else:
        p = PROBLEMS[name](); p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{name}_bounds.npy")
    return p


def hv(p, F):
    return hypervolume(p.normalise(np.asarray(F)), REF)


def tci(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def conv_hv(p, name, rundir, k):
    """mean HV over available test seeds of the first k simulations of each method (label, mean, n_seeds)."""
    out = {}
    for m in CONV:
        vals = []
        for s in TEST_SEEDS:
            f = f"{rundir}/{name}_{m}_s{s}.npz"
            if os.path.exists(f) and os.path.exists(f + ".re.json"):
                F = np.load(f)["F"]
                if len(F) >= k: vals.append(hv(p, F[:k]))
        out[m] = (float(np.mean(vals)) if vals else np.nan, len(vals))
    lhs = [hv(p, p.evaluate(initial_design(p, s, k))) for s in TEST_SEEDS]
    out["lhs"] = (float(np.mean(lhs)), len(lhs))
    return out


rows, comp_rows = [], []
for ev, (name, fam, rundir) in EVALS.items():
    p = problem(name, fam); src = PROBLEMS[fam](); n = N[fam]
    mj = name.endswith("_mj")
    rng = np.random.default_rng(2026)
    pool = src.sample(POOL, rng); pool = np.array([p.canonical(x) for x in pool]) if mj else pool
    Fpool = p.evaluate(pool)
    for k in (n, 2 * n):
        for m, (v, ns) in conv_hv(p, name, rundir, k).items():
            comp_rows.append(dict(evaluator=ev, budget=k, method=m, hv=v, n_seeds=ns))
    for prompt in PROMPTS[fam]:
        for f in sorted(glob.glob(f"llm_study/replies/*/{prompt}_rep[0-9].md")):
            model = f.split("/")[1]; rep = int(re.search(r"rep(\d+)", f).group(1))
            X1 = parse_file(f, prompt, src)["X"]; X2 = parse_file(f.replace(".md", "_round2.md"), prompt, src)["X"]
            assert len(X1) == n and len(X2) == n, (f, len(X1), len(X2))
            if mj: X1 = np.array([p.canonical(x) for x in X1]); X2 = np.array([p.canonical(x) for x in X2])
            F1, F2 = p.evaluate(X1), p.evaluate(X2); F12 = np.vstack([F1, F2])
            r = np.random.default_rng([rep, 5]); ctrl = [hv(p, np.vstack([F1, Fpool[r.choice(POOL, n, replace=False)]])) for _ in range(K)]
            U1 = (X1 - src.xl) / (src.xu - src.xl); U2 = (X2 - src.xl) / (src.xu - src.xl)
            near = np.mean([np.abs(U1 - u).max(1).min() <= 0.05 for u in U2])
            nd = nondominated_mask(F12)
            h1, h2, h12, hc = hv(p, F1), hv(p, F2), hv(p, F12), float(np.mean(ctrl))
            rows.append(dict(evaluator=ev, prompt=prompt, model=model, rep=rep, N=n, hv_round1=h1, hv_round2_alone=h2, hv_round1plus2=h12,
                             hv_round1_plus_random=hc, feedback_effect=h12 - hc, r2alone_minus_r1=h2 - h1, change_2N_minus_N=h12 - h1,
                             novelty_within_0p05_of_r1=near, r2_share_in_own_front=float(nd[n:].mean()), r2_n_in_own_front=int(nd[n:].sum()),
                             front_size=int(nd.sum())))
    print(ev, "done", flush=True)
D = pd.DataFrame(rows); D.to_csv(f"{OUT}/round2_scores.csv", index=False)
C = pd.DataFrame(comp_rows); C.to_csv(f"{OUT}/round2_conventional.csv", index=False)
keys = ["evaluator", "prompt", "model"]
S = D.groupby(keys).agg(hv_round1=("hv_round1", "mean"), hv_r2_alone=("hv_round2_alone", "mean"), hv_round1plus2=("hv_round1plus2", "mean"),
                        hv_r1_plus_random=("hv_round1_plus_random", "mean"), effect=("feedback_effect", "mean"),
                        effect_ci95_t_df2=("feedback_effect", tci), reps_effect_positive=("feedback_effect", lambda x: int((x > 0).sum())),
                        r2alone_minus_r1=("r2alone_minus_r1", "mean"), near_r1=("novelty_within_0p05_of_r1", "mean"),
                        in_own_front=("r2_share_in_own_front", "mean")).reset_index()
S.to_csv(f"{OUT}/round2_summary.csv", index=False)
# pooled per evaluator x prompt (9 runs; reps/models not independent -> exploratory)
P = []
for (ev, pr), g in D.groupby(["evaluator", "prompt"]):
    e = g.feedback_effect.values
    try: w = stats.wilcoxon(e).pvalue
    except ValueError: w = np.nan
    P.append(dict(evaluator=ev, prompt=pr, n_runs=len(e), effect_mean=e.mean(), effect_ci95_t=tci(e), n_positive=int((e > 0).sum()), wilcoxon_p_exploratory=w))
P = pd.DataFrame(P); P.to_csv(f"{OUT}/round2_pooled.csv", index=False)
pd.set_option("display.width", 250); print(S.round(3).to_string(index=False)); print(P.round(3).to_string(index=False)); print(C.round(3).to_string(index=False))
