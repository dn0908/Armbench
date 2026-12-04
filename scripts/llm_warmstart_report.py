"""LLM warm start vs LHS start (EXPLORATORY, 3 reps). HV (ref 1.1, frozen MJ_BOUNDS) at 20/50/100/200 sims from raw npz, paired diff, and
'simulations saved' = (LHS-mean-curve sims needed to reach the LLM run's HV at b sims) - b, b in 20/50/100, interpolated on the LHS mean curve (seeds 0-2);
if the LLM HV is above the LHS mean at 200 the saving is censored (lower bound, counted).  Writes llm_study/scores/warmstart.md"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy.stats import t
from robot_arm_bench.hv import hypervolume
from robot_arm_bench.instances import get_problem
from robot_arm_bench.protocol import MJ_BOUNDS, REFS, PRIMARY_REF
REF = REFS[PRIMARY_REF]; B = [20, 50, 100, 200]; SB = [20, 50, 100]
ci = lambda x: (np.mean(x), t.ppf(.975, len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x)))
f = lambda x: "%.3f ± %.3f" % ci(x); f1 = lambda x: "%.0f ± %.0f" % ci(x)
out = ["# LLM warm start (EXPLORATORY, n=3 reps per cell; mean ± 95% t-CI, df=2; HV at ref 1.1)\n",
       "Start = the model's round-1 `*_named` designs vs the shared LHS start (C1 headline seeds 0-2); paired diff = LLM − LHS, same seed.\n"]
for reg, d, meths, n0 in (("easy_mj", "results/raw/llm_warmstart", ("botorch_nehvi_q1", "sa_nsga2"), 20), ("medium_mj", "results/raw/llm_warmstart_medium", ("sa_nsga2",), 25)):
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    curve = lambda F: np.array([hypervolume(p.normalise(F[:k]), REF) for k in range(1, 201)])
    for meth in meths:
        Lc = np.array([curve(np.load(f"results/raw/main/runs/{reg}_{meth}_s{s}.npz")["F"]) for s in range(3)]); L = Lc[:, [k - 1 for k in B]]
        mean = np.maximum.accumulate(Lc.mean(0)); ks = np.arange(1, 201)
        out += [f"\n## {reg} — {meth}\n", "| start | " + " | ".join(f"HV@{k}" for k in B) + " |", "|---|" + "---|" * 4, "| LHS (C1) | " + " | ".join(f(L[:, i]) for i in range(4)) + " |"]
        rows = []
        for m in ("claude", "gpt", "gemini"):
            fs = [f"{d}/{m}_rep{r}_{meth}.npz" for r in (1, 2, 3)]
            if not all(os.path.exists(x) for x in fs): continue
            C = np.array([curve(np.load(x)["F"]) for x in fs]); H = C[:, [k - 1 for k in B]]
            out.append(f"| {m} | " + " | ".join(f(H[:, i]) for i in range(4)) + " |")
            sv, cens = [], []
            for c in C:
                r, cc = [], []
                for bb in SB:
                    h = c[bb - 1]
                    if h > mean[-1]: r.append(200 - bb); cc.append(1)          # censored: LHS never reaches it in 200
                    else: r.append(np.interp(h, mean, ks) - bb); cc.append(0)
                sv.append(r); cens.append(cc)
            rows.append((m, H - L, np.array(sv), np.array(cens)))
        out.append("\nPaired HV difference (LLM − LHS):\n\n| model | " + " | ".join(f"Δ@{k}" for k in B) + " | reps Δ>0 @200 |\n|---|" + "---|" * 5)
        for m, dd, sv, ce in rows: out.append(f"| {m} | " + " | ".join(f(dd[:, i]) for i in range(4)) + f" | {(dd[:, 3] > 0).sum()}/3 |")
        out.append("\nSimulations saved (LHS sims needed to match the LLM run's HV at b sims, minus b; negative = LLM start behind; ≥ = censored at 200):\n\n| model | " + " | ".join(f"saved@{b}" for b in SB) + " |\n|---|" + "---|" * 3)
        for m, dd, sv, ce in rows: out.append(f"| {m} | " + " | ".join(("≥" if ce[:, i].any() else "") + f1(sv[:, i]) + (f" ({int(ce[:, i].sum())}/3 censored)" if ce[:, i].any() else "") for i in range(3)) + " |")
open("llm_study/scores/warmstart.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
