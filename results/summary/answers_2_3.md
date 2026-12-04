# Answers 2 and 3 (read-only, 2026-11-29)

## 2. Instance runs: mean HV gap at 200 sims vs the tuned GA

**Data caveat: thin, supportive only.** Instances i1–i7 per task (n = 7 instances), seeds 0–4 only (5 runs per method per instance). BoTorch q1 has 200 sims; the other methods have 500, truncated to 200 for HV. Spatial has no BoTorch instance runs. Normalisation is the frozen per-regime bounds (ref point 1.1). The reference front is the union of that instance's runs, so gaps are provisional. No significance tests were run. Values are the mean over instances of the per-instance seed-mean gap; Δ = method gap minus tuned-GA gap (negative = better than the GA); (k/7) = number of instances where the method beats the tuned GA.

| Task | n inst | Tuned GA gap | BoTorch q1 Δ | SA-NSGA-II Δ | GP-BO Δ | Random Δ | Ranking matches headline instance? |
|---|---|---|---|---|---|---|---|
| easy_mj | 7 | 0.089 | −0.043 (7/7) | −0.024 (7/7) | −0.006 (5/7) | +0.109 | Yes. BoTorch and SA-NSGA-II beat the GA, GP-BO barely does. |
| medium_mj | 7 | 0.109 | −0.010 (5/7) | −0.005 (4/7) | +0.012 (1/7) | +0.055 | Mostly. Differences are small; BoTorch's edge is slightly stronger than the headline's null. |
| spatial | 7 | 0.150 | not run | −0.022 (7/7) | +0.096 (0/7) | +0.065 | Partly. GP-BO clearly worse as in the headline; SA-NSGA-II better than the GA here, headline says roughly equal. |
| gripper | 7 | 0.012 | 0.000 (2/7) | −0.003 (7/7) | 0.000 (2/7) | +0.104 | Yes. All methods except random are within ~0.003 at 200 sims. |

Absolute mean gaps at 200 sims (BoTorch q1 / SA-NSGA-II / GP-BO / GA / random): easy_mj 0.047 / 0.065 / 0.083 / 0.089 / 0.198; medium_mj 0.099 / 0.104 / 0.121 / 0.109 / 0.164; spatial – / 0.128 / 0.246 / 0.150 / 0.215; gripper 0.012 / 0.009 / 0.012 / 0.012 / 0.117.

## 3. Public code link and clean release folder

No public repo or archive link exists. The project is not under git, and no GitHub/Zenodo/OSF reference was found in the README or markdown files. Nothing was created.

Proposed release contents (about 140 MB total excluding `.venv`, which is 6.7 GB and left out; dropping `.partial.npz` checkpoints saves about 13 MB):

| Contents | Where | Size |
|---|---|---|
| Code | `robot_arm_bench/` (288 KB), `scripts/` (448 KB), `tests/` (152 KB) | about 0.9 MB |
| Frozen protocol and docs | `robot_arm_bench/protocol.py`, `configs/frozen/` (52 KB), `DEVIATIONS.md` (36 KB), `CLAUDE.md`, `README.md`, `ENVIRONMENT.md`, `requirements.lock` | under 0.2 MB |
| Raw MuJoCo runs (headline, instances) | `results/raw/main` | 100 MB (of which `runs/` 75 MB) |
| Timing runs | `results/raw/timing` (2.1 MB), `results/raw/timing_slow` (472 KB) | about 2.6 MB |
| C3 surrogate study | `results/summary/c3` (incl. `cal/` 924 KB) | 4.1 MB |
| Analysis outputs and figures | `results/summary` | 2.3 MB |
| LLM warm start | `results/raw/llm_warmstart` (224 KB), `results/raw/llm_warmstart_medium` (156 KB) | about 0.4 MB |
| Phase 1–2 raw runs | `results/summary/v2` (includes `runs/` 10 MB, `llm_study/replies/` 1.3 MB) | 24 MB |
| LLM prompts and chat logs | `llm_study/replies/` (claude, gemini, gpt, `log.csv`, protocol file) | 0.6 MB |

Decisions before release: whether to drop the superseded `results/summary/c3_*` and `smoke*` folders, and whether to keep the first-pilot `results_v1` (0.5 MB).
