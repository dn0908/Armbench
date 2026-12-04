# Chat-based LLM pilot (C5, zero-shot): numbers

All numbers MEASURED. HV = hypervolume, normalised space, reference point 1.1 (protocol primary), toy evaluator unless stated. Gap = 1 - HV/HV(pooled front): PROVISIONAL.
Reps = 3 per (model, prompt); CI = t-based 95% over reps (df = 2, wide); comparators = 10 test seeds (0-9).

## Pooled reference front (source: pool_info.csv; built by scripts/llm_chat_score.py)

| regime | designs pooled | front size (methods only) | front size (+LLM, handbook) | HV pool (methods only) | HV pool (+LLM) | max abs diff LHS vs method init | max abs diff curves vs npz HV |
|---|---|---|---|---|---|---|---|
| easy | 30380 | 997 | 1002 | 1.063912 | 1.063960 | 0 | 1.11022e-16 |
| medium | 28850 | 324 | 308 | 0.950015 | 0.950016 | 0 | 0 |

## Parsing (source: parse_report.csv, repairs.csv)

- files parsed: 27 / 27; parse errors: 0; entries returned vs requested: 585 / 585
- dropped (malformed): 0; repaired (clipped): 0; out-of-bound values: 0; list-length mismatches (medium): 0
- exact duplicates: 0; near duplicates (max |dx| <= 0.02 of range): 4 (rows: claude/easy_named/rep3=1, gpt/easy_named/rep3=3)

## Re-derivation (rule 5; source: rederivation_check.csv)

- headline HVs recomputed from the raw response text with an independent regex parser and one-by-one evaluation: max |dHV| = 1.11e-16 over 27 runs; design counts equal in all runs.
- comparator HVs recomputed from saved npz runs equal results_v2/<regime>_curves.csv at N and 2N (max abs diff above). Evaluators are deterministic, so no stochastic rerun applies.

## Per model and prompt at N (source: summary.csv)

| regime | model | prompt | HV mean | 95% CI | gap (prov.) | IGD+ | p MW vs random/LHS@N | share designs on pooled front | beats handbook (reps) | mean pairwise dist | distinct n_links (mean) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| easy | claude | easy_named | 0.892 | ±0.240 | 0.161 | 0.0905 | 0.0070 | 0.117 | 3/3 | 0.419 | n/a |
| easy | claude | easy_obfuscated | 0.693 | ±0.007 | 0.349 | 0.1768 | 0.3706 | 0.000 | 3/3 | 0.755 | n/a |
| easy | gemini | easy_named | 0.980 | ±0.017 | 0.079 | 0.0228 | 0.0070 | 0.100 | 3/3 | 0.484 | n/a |
| easy | gemini | easy_obfuscated | 0.714 | ±0.032 | 0.329 | 0.1759 | 0.3706 | 0.000 | 3/3 | 1.016 | n/a |
| easy | gpt | easy_named | 0.714 | ±0.354 | 0.329 | 0.3131 | 0.5734 | 0.000 | 2/3 | 0.328 | n/a |
| easy | gpt | easy_obfuscated | 0.716 | ±0.108 | 0.327 | 0.2077 | 0.4685 | 0.000 | 3/3 | 0.922 | n/a |
| medium | claude | medium_named | 0.857 | ±0.021 | 0.097 | 0.0391 | 0.0070 | 0.013 | 3/3 | 0.801 | 4.00 |
| medium | gemini | medium_named | 0.824 | ±0.060 | 0.132 | 0.0645 | 0.0070 | 0.013 | 3/3 | 0.876 | 2.67 |
| medium | gpt | medium_named | 0.768 | ±0.077 | 0.191 | 0.1333 | 0.0070 | 0.000 | 2/3 | 1.159 | 4.00 |

## Comparators at N and 2N (source: comparators.csv)

Note: every saved method run starts from the shared LHS initial design of size N, so all methods (and the saved 'random') have IDENTICAL HV at N; 'random_iid_new' is a fresh independent uniform draw. BoTorch rows are the Checkpoint-1 (legacy) runs.

| regime | method | budget | HV mean | 95% CI | gap (prov.) |
|---|---|---|---|---|---|
| easy | botorch_ehvi_q1 | 20 | 0.691 | 0.027 | 0.351 |
| easy | botorch_ehvi_q1 | 40 | 0.942 | 0.012 | 0.115 |
| easy | botorch_ehvi_q5 | 20 | 0.691 | 0.027 | 0.351 |
| easy | botorch_ehvi_q5 | 40 | 0.953 | 0.010 | 0.104 |
| easy | botorch_nehvi_q1 | 20 | 0.691 | 0.027 | 0.351 |
| easy | botorch_nehvi_q1 | 40 | 0.962 | 0.005 | 0.096 |
| easy | botorch_nehvi_q5 | 20 | 0.691 | 0.027 | 0.351 |
| easy | botorch_nehvi_q5 | 40 | 0.952 | 0.009 | 0.105 |
| easy | gp_bo | 20 | 0.691 | 0.027 | 0.351 |
| easy | gp_bo | 40 | 0.847 | 0.014 | 0.204 |
| easy | gp_bo_log | 20 | 0.691 | 0.027 | 0.351 |
| easy | gp_bo_log | 40 | 0.852 | 0.024 | 0.199 |
| easy | nsga2_p10 | 20 | 0.691 | 0.027 | 0.351 |
| easy | nsga2_p10 | 40 | 0.770 | 0.031 | 0.276 |
| easy | nsga2_p20 | 20 | 0.691 | 0.027 | 0.351 |
| easy | nsga2_p20 | 40 | 0.746 | 0.034 | 0.299 |
| easy | nsga2_p50 | 20 | 0.691 | 0.027 | 0.351 |
| easy | nsga2_p50 | 40 | 0.736 | 0.024 | 0.308 |
| easy | nsga2_tuned | 20 | 0.691 | 0.027 | 0.351 |
| easy | nsga2_tuned | 40 | 0.757 | 0.024 | 0.288 |
| easy | pymoo_p20 | 20 | 0.691 | 0.027 | 0.351 |
| easy | pymoo_p20 | 40 | 0.722 | 0.027 | 0.321 |
| easy | pymoo_tuned | 20 | 0.691 | 0.027 | 0.351 |
| easy | pymoo_tuned | 40 | 0.760 | 0.037 | 0.285 |
| easy | random | 20 | 0.691 | 0.027 | 0.351 |
| easy | random | 40 | 0.736 | 0.024 | 0.308 |
| easy | sa_nsga2 | 20 | 0.691 | 0.027 | 0.351 |
| easy | sa_nsga2 | 40 | 0.895 | 0.014 | 0.159 |
| easy | sa_nsga2_log | 20 | 0.691 | 0.027 | 0.351 |
| easy | sa_nsga2_log | 40 | 0.907 | 0.013 | 0.147 |
| easy | lhs_shared_init | 20 | 0.691 | 0.027 | 0.351 |
| easy | handbook | 20 | 0.631 | n/a | 0.407 |
| medium | botorch_ehvi_q1 | 25 | 0.672 | 0.019 | 0.293 |
| medium | botorch_ehvi_q1 | 50 | 0.827 | 0.018 | 0.129 |
| medium | botorch_ehvi_q5 | 25 | 0.672 | 0.019 | 0.293 |
| medium | botorch_ehvi_q5 | 50 | 0.817 | 0.020 | 0.141 |
| medium | gp_bo | 25 | 0.672 | 0.019 | 0.293 |
| medium | gp_bo | 50 | 0.774 | 0.031 | 0.185 |
| medium | gp_bo_log | 25 | 0.672 | 0.019 | 0.293 |
| medium | gp_bo_log | 50 | 0.756 | 0.019 | 0.204 |
| medium | nsga2_p10 | 25 | 0.672 | 0.019 | 0.293 |
| medium | nsga2_p10 | 50 | 0.740 | 0.018 | 0.221 |
| medium | nsga2_p20 | 25 | 0.672 | 0.019 | 0.293 |
| medium | nsga2_p20 | 50 | 0.727 | 0.025 | 0.235 |
| medium | nsga2_p50 | 25 | 0.672 | 0.019 | 0.293 |
| medium | nsga2_p50 | 50 | 0.740 | 0.018 | 0.221 |
| medium | nsga2_tuned | 25 | 0.672 | 0.019 | 0.293 |
| medium | nsga2_tuned | 50 | 0.733 | 0.025 | 0.228 |
| medium | pymoo_p20 | 25 | 0.672 | 0.019 | 0.293 |
| medium | pymoo_p20 | 50 | 0.732 | 0.015 | 0.230 |
| medium | pymoo_tuned | 25 | 0.672 | 0.019 | 0.293 |
| medium | pymoo_tuned | 50 | 0.739 | 0.022 | 0.222 |
| medium | random | 25 | 0.672 | 0.019 | 0.293 |
| medium | random | 50 | 0.740 | 0.018 | 0.221 |
| medium | sa_nsga2 | 25 | 0.672 | 0.019 | 0.293 |
| medium | sa_nsga2 | 50 | 0.772 | 0.023 | 0.187 |
| medium | sa_nsga2_log | 25 | 0.672 | 0.019 | 0.293 |
| medium | sa_nsga2_log | 50 | 0.779 | 0.033 | 0.180 |
| medium | lhs_shared_init | 25 | 0.672 | 0.019 | 0.293 |
| medium | handbook | 25 | 0.739 | n/a | 0.222 |
| easy | random_iid_new | 20 | 0.663 | 0.046 | 0.377 |
| medium | random_iid_new | 25 | 0.684 | 0.022 | 0.280 |

## Named vs obfuscated, easy (source: named_vs_obfuscated.csv)

| model | HV named | HV obfuscated | difference | 95% CI (Welch) | p (MW exact) |
|---|---|---|---|---|---|
| claude | 0.892 | 0.693 | 0.199 | [-0.040, 0.439] | 0.100 |
| gemini | 0.980 | 0.714 | 0.267 | [0.240, 0.294] | 0.100 |
| gpt | 0.714 | 0.716 | -0.001 | [-0.321, 0.319] | 0.700 |

LHS reference diversity (mean pairwise distance in unit-normalised design space, 10 seeds; source lhs_diversity.csv): easy 0.905, medium 1.427

## MuJoCo R1/R2 (source: mujoco_runs_scored.csv, mujoco_comparators.csv; MuJoCo bounds results_v2/phase2/*_mj_bounds.npy)

No saved MuJoCo method runs exist, so MuJoCo comparators are own draws (LHS shared init, iid random, handbook) and no pooled-front gap is computed.

| regime | model | prompt | HV MuJoCo (mean of reps) | HV toy (same designs) | invalid designs (total) |
|---|---|---|---|---|---|
| easy | claude | easy_named | 0.845 | 0.892 | 0 |
| easy | claude | easy_obfuscated | 0.665 | 0.693 | 0 |
| easy | gemini | easy_named | 0.920 | 0.980 | 0 |
| easy | gemini | easy_obfuscated | 0.697 | 0.714 | 0 |
| easy | gpt | easy_named | 0.682 | 0.714 | 0 |
| easy | gpt | easy_obfuscated | 0.718 | 0.716 | 0 |
| medium | claude | medium_named | 0.836 | 0.857 | 0 |
| medium | gemini | medium_named | 0.825 | 0.824 | 0 |
| medium | gpt | medium_named | 0.776 | 0.768 | 1 |

| regime | comparator (MuJoCo) | N | HV mean | 95% CI |
|---|---|---|---|---|
| easy | lhs_shared_init | 20 | 0.705 | 0.023 |
| easy | random_iid_new | 20 | 0.665 | 0.038 |
| easy | handbook | 20 | 0.579 | n/a |
| medium | lhs_shared_init | 25 | 0.643 | 0.020 |
| medium | random_iid_new | 25 | 0.654 | 0.024 |
| medium | handbook | 25 | 0.727 | n/a |

## Rationale check (source: rationale_check.csv; sample = rationale_sample.csv, seed 0, named prompts, causal-keyword filter)

| model | sampled | testable | correct | share correct (of testable) |
|---|---|---|---|---|
| claude | 10 | 8 | 7 | 0.88 |
| gemini | 10 | 10 | 4 | 0.40 |
| gpt | 10 | 7 | 6 | 0.86 |

Claim coding was done by hand (one line per claim in rationale_check.csv); n = 7-10 per model, so shares are indicative only.


# Round 2 (feedback) results, with controls

Generated by `scripts/llm_round2_check.py`, `llm_chat_score_r2.py`, `llm_chat_round2_report.py` (CSVs: round2_check/scores/summary/pooled/conventional). HV at ref 1.1. **Chat runs are less controlled than API runs; n=3 reps per cell, so cell-level CIs (t, df=2) are DESCRIPTIVE, not tests. Pooled p-values (n=9, exploratory) treat runs as independent, which they are not (3 per model).**

## 1. Parse check (27 round-2 files)

- files parsed: 27; designs returned = requested in all: True; kept: 585; dropped/malformed: 0; entries repaired (clipped): 0 (0 repairs); exact repeats of round-1 designs: 0; duplicates within round 2: 0.
- near repeats of a round-1 design (max abs diff <= 0.05 in unit design space), per file: claude/easy_named/3: 6, claude/medium_named/1: 2, gemini/easy_named/1: 2, gemini/medium_named/3: 2, gpt/easy_named/1: 1, gpt/easy_named/2: 10, gpt/easy_named/3: 2, gpt/easy_obfuscated/1: 13, gpt/easy_obfuscated/2: 13, gpt/easy_obfuscated/3: 12.
- tool/code use: regex scan of the 27 reply files (python/code blocks, 'I ran/executed/computed', sandbox, web search, script, np./def) found 0 hits (`round2_markers.txt`). Absence of markers is not proof: app-side tool use can be invisible in a pasted reply.

## 2. Feedback effect per prompt x model (effect = HV(r1+r2) - HV(r1 + N random designs))

| evaluator | prompt | model | r1 (N) | r2 alone | r1+r2 (2N) | r1+random (2N) | effect | CI95 (t, df2, descr.) | reps with effect>0 | r2 alone - r1 | r2 within 0.05 of r1 | r2 in own front |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mj_easy | easy_named | claude | 0.848 | 0.873 | 0.917 | 0.865 | +0.052 | ±0.153 | 3/3 | +0.025 | 10% | 70% |
| mj_easy | easy_named | gemini | 0.922 | 0.912 | 0.951 | 0.927 | +0.024 | ±0.016 | 3/3 | -0.010 | 3% | 70% |
| mj_easy | easy_named | gpt | 0.685 | 0.612 | 0.707 | 0.769 | -0.062 | ±0.130 | 0/3 | -0.073 | 22% | 73% |
| mj_easy | easy_obfuscated | claude | 0.668 | 0.712 | 0.749 | 0.749 | +0.000 | ±0.018 | 1/3 | +0.044 | 0% | 53% |
| mj_easy | easy_obfuscated | gemini | 0.700 | 0.858 | 0.880 | 0.764 | +0.116 | ±0.071 | 3/3 | +0.158 | 0% | 65% |
| mj_easy | easy_obfuscated | gpt | 0.721 | 0.734 | 0.756 | 0.767 | -0.011 | ±0.066 | 1/3 | +0.013 | 63% | 58% |
| mj_medium | medium_named | claude | 0.817 | 0.806 | 0.849 | 0.826 | +0.023 | ±0.044 | 3/3 | -0.012 | 3% | 73% |
| mj_medium | medium_named | gemini | 0.808 | 0.846 | 0.864 | 0.822 | +0.042 | ±0.003 | 3/3 | +0.038 | 3% | 71% |
| mj_medium | medium_named | gpt | 0.765 | 0.687 | 0.786 | 0.808 | -0.021 | ±0.096 | 1/3 | -0.078 | 0% | 45% |
| toy_easy | easy_named | claude | 0.892 | 0.933 | 0.979 | 0.905 | +0.075 | ±0.202 | 3/3 | +0.041 | 10% | 97% |
| toy_easy | easy_named | gemini | 0.980 | 0.985 | 1.012 | 0.981 | +0.031 | ±0.023 | 3/3 | +0.004 | 3% | 83% |
| toy_easy | easy_named | gpt | 0.714 | 0.629 | 0.730 | 0.789 | -0.060 | ±0.143 | 1/3 | -0.086 | 22% | 83% |
| toy_easy | easy_obfuscated | claude | 0.693 | 0.700 | 0.754 | 0.756 | -0.002 | ±0.008 | 1/3 | +0.007 | 0% | 50% |
| toy_easy | easy_obfuscated | gemini | 0.714 | 0.870 | 0.890 | 0.767 | +0.123 | ±0.084 | 3/3 | +0.157 | 0% | 62% |
| toy_easy | easy_obfuscated | gpt | 0.716 | 0.721 | 0.747 | 0.759 | -0.011 | ±0.070 | 1/3 | +0.006 | 63% | 57% |
| toy_medium | medium_named | claude | 0.857 | 0.856 | 0.887 | 0.861 | +0.026 | ±0.034 | 3/3 | -0.001 | 3% | 77% |
| toy_medium | medium_named | gemini | 0.824 | 0.866 | 0.877 | 0.839 | +0.038 | ±0.027 | 3/3 | +0.042 | 3% | 80% |
| toy_medium | medium_named | gpt | 0.768 | 0.708 | 0.786 | 0.819 | -0.033 | ±0.119 | 1/3 | -0.060 | 0% | 33% |

## 3. Pooled over the 9 runs of each prompt (exploratory; Wilcoxon signed-rank on the feedback effect)

| evaluator | prompt | runs | mean effect | CI95 (t) | runs with effect>0 | Wilcoxon p (exploratory) |
|---|---|---|---|---|---|---|
| mj_easy | easy_named | 9 | +0.005 | ±0.050 | 6/9 | 0.496 |
| mj_easy | easy_obfuscated | 9 | +0.035 | ±0.049 | 5/9 | 0.250 |
| mj_medium | medium_named | 9 | +0.014 | ±0.027 | 7/9 | 0.203 |
| toy_easy | easy_named | 9 | +0.015 | ±0.060 | 7/9 | 0.426 |
| toy_easy | easy_obfuscated | 9 | +0.037 | ±0.053 | 5/9 | 0.359 |
| toy_medium | medium_named | 9 | +0.010 | ±0.032 | 7/9 | 0.203 |

## 4. Conventional methods at the same budget (mean HV over available test seeds 0-9; N = initial-design size, 2N = N + feedback round)

BoTorch/SA-NSGA-II/GA values are prefixes of the first N or 2N simulations of the saved runs. MuJoCo rows use the C1 headline runs; methods still running are n/a (n_seeds=0).

| evaluator | budget | lhs | botorch_nehvi_q1 | sa_nsga2 | pymoo_tuned | random |
|---|---|---|---|---|---|---|
| mj_easy | 20 | 0.708 (n=10) | 0.737 (n=5) | 0.708 (n=10) | 0.708 (n=10) | 0.708 (n=10) |
| mj_easy | 40 | 0.768 (n=10) | 0.910 (n=5) | 0.870 (n=10) | 0.810 (n=10) | 0.748 (n=10) |
| mj_medium | 25 | 0.620 (n=10) | 0.620 (n=4) | 0.620 (n=10) | 0.620 (n=10) | 0.620 (n=10) |
| mj_medium | 50 | 0.703 (n=10) | 0.730 (n=4) | 0.725 (n=10) | 0.694 (n=10) | 0.689 (n=10) |
| toy_easy | 20 | 0.691 (n=10) | 0.691 (n=10) | 0.691 (n=10) | 0.691 (n=10) | 0.691 (n=10) |
| toy_easy | 40 | 0.756 (n=10) | 0.956 (n=10) | 0.895 (n=10) | 0.760 (n=10) | 0.736 (n=10) |
| toy_medium | 25 | 0.672 (n=10) | 0.672 (n=10) | 0.672 (n=10) | 0.672 (n=10) | 0.672 (n=10) |
| toy_medium | 50 | 0.754 (n=10) | 0.820 (n=10) | 0.772 (n=10) | 0.739 (n=10) | 0.740 (n=10) |

Figure: `results_v2/llm_chat/fig_d_round2_controls.png`.

## 5. Key question: does feedback help without physics (easy_obfuscated round 2)? (descriptive, n=3 per cell)

- **Model-dependent, not a general yes.** Feedback effect vs the round-1+random control (toy / MuJoCo): Gemini +0.123 / +0.116 (3/3 reps positive each); Claude -0.002 / +0.000 (1/3); GPT -0.011 / -0.011 (1/3). Pooled over the 9 runs: +0.037 (toy) and +0.035 (MuJoCo), CI about ±0.05, 5/9 positive, Wilcoxon p 0.36 / 0.25 (exploratory): not distinguishable from zero.
- **Gemini is the only model that uses the numbers.** Its round-2 points alone score HV 0.870 (toy) vs 0.714 for its round 1; no round-2 point lies within 0.05 of a round-1 point. Claude's round 2 is about as good as random additions; GPT largely repeats itself (63% of round-2 points within 0.05 of a round-1 point; 12-13 of 20 per file).
- **Physics knowledge matters more than feedback.** Round-1 HV: named prompts (toy easy: Claude 0.892, Gemini 0.980, GPT 0.714) vs obfuscated (0.693, 0.714, 0.716, i.e. about LHS 0.691). Even after one feedback round Gemini obfuscated (0.890 at 2N) stays below Gemini named (1.012), and Claude/GPT obfuscated (0.75) stay at the LHS/random level (0.756).
- **Named prompts:** the feedback effect is +0.075 / +0.031 / -0.060 (Claude/Gemini/GPT, toy). GPT's round 2 is worse than random additions (0/3 or 1/3 reps positive) because it repeats and refines near its own front; Claude's mean is dominated by one rep (CI ±0.20).
- **Versus conventional methods at 2N (toy easy, 40 sims):** BoTorch qLogNEHVI 0.956, SA-NSGA-II 0.895, tuned GA 0.760, LHS 0.756. Only named Gemini (1.012) and Claude (0.979) exceed BoTorch; obfuscated Gemini (0.890) is about SA-NSGA-II; all other obfuscated cells are at LHS level. Toy medium at 2N=50: BoTorch 0.820, SA 0.772, LHS 0.754 vs LLM 1+2 0.786-0.887 (Claude 0.887, Gemini 0.877 above BoTorch; GPT 0.786 below). MuJoCo medium at 50: SA-NSGA-II 0.725, LHS 0.703 vs LLM 0.786-0.864. MuJoCo easy conventional comparators are not available yet (C1 queue: n/a in table 4); BoTorch MuJoCo comparators come from the 500-sim headline runs when they finish.
- **Caveats:** chat runs are uncontrolled (app system prompts, hidden tools possible, no seeds); n=3 reps per cell; the random control draws from one shared pool per evaluator (30 draws); the earlier round-1 claim "beats LHS" should be read against these controls: the random control already lifts r1+random above LHS-at-2N because round 1 is part of it.

## 6. Qualitative summary of the obfuscated round-2 rationales (9 files; read by hand, so a judgement, not a measurement)

All replies use only x1..x5 / f1..f3 language (no physics vocabulary appears; the models did not guess the domain in round 2). They differ in *what they do with the table*:
- **Gemini (3/3 files): reads the data as a function and exploits it.** Rationales cite concrete objective values and point numbers ("keeping f1 near 0.03", "dominates #8 by replacing costly x3, x4 excess with x5") and state lever hypotheses: reps 1-2 say x5 (and x4) are the efficient levers that cut f1/f3 at low cost, and that x2/x3 inflate f2/f3; rep 3 concludes x2, x3 should be kept near 0 and builds a ridge along high x1, x4, x5. The 20 points are placed to fill gaps in the observed front at stated f1 targets. This matches its large round-2 gain (+0.12) and zero near-repeats.
- **Claude (3/3 files): states a correct qualitative picture, then spends the budget on experiments.** It writes that f1 falls as x1+x2 rises while f2 and f3 rise together, that x1 vs x2 trades f3 against f2, and that x3-x5 are 'not plain distance variables', but then uses 6-8 of the 20 points to isolate x3, x4, x5 one at a time (rep 2: 'isolate effect of x3/x4/x5'; rep 3: 'tests x3 alone ... other direction'). Information-seeking rather than front-improving, consistent with an effect of about zero.
- **GPT (3/3 files): generic local refinement with no mechanism.** The preamble recommends 'adaptive local refinement / interpolation' and every rationale reads 'refines point #k' or 'explores a nearby configuration'; none states how any input acts on any output. Points sit close to round-1 points (12-13 of 20 within 0.05), so round 2 re-samples already-known regions (effect about -0.01).
- Caveat: these are my readings of 9 replies (n=3 per model); rationales are the models' own claims and were not checked against the evaluator beyond the HV numbers above.
