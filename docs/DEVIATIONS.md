# Deviations log

Entries are dated. `robot_arm_bench/protocol.py` itself is unchanged (frozen).

## 2026-11-17 — Environment change (Phase 0)
Pilot results in `results/` (README numbers) came from an earlier environment (numpy/sklearn only).
Phase 0 built `.venv` (Python 3.10.12; versions in `ENVIRONMENT.md`, exact pins in `requirements.lock`) with
numpy 2.2.6, scipy 1.15.3, scikit-learn 1.7.2, torch 2.14.1, botorch 0.16.1, pymoo 0.6.2, mujoco 3.17.0.
Torch work uses float64, 1 thread, `torch.use_deterministic_algorithms(True)`.

## 2026-11-17 — Old runs reproduce only up to floating-point drift
Re-running easy, seeds 0–1, 200 sims, 7 methods in the new environment (Phase 0, scratch dir):
random identical designs (objectives differ ≤ 4e-15); NSGA-II designs differ at the 1e-16 level, mean HV equal to 4 digits;
GP-BO seed 1 and SA-NSGA-II seeds 0–1 diverge (GP hyper-parameter fitting amplifies ulp differences).
Ranking unchanged (SA-NSGA-II > GP-BO > tuned GA > pop 20 > random). Treat `results/` as pilot numbers from a different
environment; bit-for-bit reproduction (rule 5) is checked within the new environment from now on.

## 2026-11-17 — Phase-1 method fixes (all methods rerun into `results/summary/v2/`; `results/` kept as pilot)
* **Shared initial design.** Every method starts from the same Latin hypercube per seed
  (`robot_arm_bench.evaluator.initial_design`, n0 = max(20, 2·n_var+1): easy 20, medium 25), and all n0 simulations count.
  GAs: first population = this design (extended with random designs if pop > n0, truncated by NSGA-II survival if pop < n0).
  Random search = shared design + random designs. Previously GP methods used n_init = max(2d+1, 11) and GAs used their own LHS.
* **Deduplication.** A proposal that canonicalises to an already simulated design is answered from a cache, costs no
  simulation, and is counted (`n_dup` in run metadata). ParEGO and SA-NSGA-II additionally exclude simulated designs from candidates.
* **Log-transform ablation.** Optional flag `log_transform` (log of torque and sag inside the surrogate). Default off.
* **Library methods added** (`methods/lib.py`): BoTorch qLogNEHVI (q=1, q=5; one SingleTaskGP per objective,
  fitted noise, Standardize outcomes, protocol-normalised objectives, reference point = primary ref) and pymoo NSGA-II
  (MixedVariableGA with RankAndCrowding, binary tournament, rounded SBX/PM for the integer `n_links`).
  numpy implementations remain as cross-checks.
* **GA re-tuning.** Because the algorithms changed (shared initial design), both GA implementations are re-tuned on
  TUNING_SEEDS only (`results/summary/v2/<regime>_ga_tuned.json`, `<regime>_pymoo_ga_tuned.json`).
* **Re-evaluation gap** (item 7 of the Phase-0 critique): not leakage, since nothing is tuned on it. It stays a fixed
  analysis step: a sklearn GP fitted on the run's data, searched with NSGA-II, 30 designs re-simulated (`reeval_*` columns).
  Additionally reported with each method's own surrogate where one exists (`own_*` columns; SA-NSGA-II, BoTorch).

## 2026-11-17 — BoTorch method choice, GPU, runner (user decision after Phase-1 compute check)
* **Main BoTorch method = qLogEHVI** (`botorch.acquisition.multi_objective.logei.qLogExpectedHypervolumeImprovement`,
  verified in botorch 0.16.1), q=1 and q=5, because the R1–R3 evaluators are deterministic. Standard tutorial settings, not cut:
  10 restarts, 512 raw samples, 128 MC samples, batch_limit 5, maxiter 200; q=5 built sequentially.
  Variant names: `botorch_ehvi_q1`, `botorch_ehvi_q5`.
* **qLogNEHVI is kept as an extra on easy only** (`botorch_nehvi_q1/q5`, renamed from the first `botorch_q1/q5` files) and is reserved for
  the noisy R4 regime. Those easy runs used lighter settings (8 restarts, 128 raw samples, 64 MC samples) and ran 12-way parallel on CPU:
  **HV-only, wall-clock contaminated, not used for timing.**
* **BoTorch runs on the GPU** (RTX 3090 Ti, float64, `torch.set_num_threads(1)` and `set_num_interop_threads(1)` inside every worker,
  deterministic ops with `warn_only` on CUDA). GPU kernels are not guaranteed bit-reproducible; reproduction of BoTorch runs is reported up to that.
* **Log-transform ablation dropped for BoTorch**: with log(Fn) many designs tie (clamped values), and BoTorch's box decomposition
  stalled on the ties (`compute_local_upper_bounds`, >10 min on a 50-sim run). With a shifted log it ran but was several times slower.
  Kept for sklearn-GP methods (`gp_bo_log`, `sa_nsga2_log`).
* **Runner**: nohup launch, resume (a run is skipped if its `.curve.csv`/`.re.json` sidecars exist), spawn-context workers (CUDA),
  interleaved expensive/cheap jobs, progress line every 10 sims in `<out>/progress/<run>.log`.
* **Timing is separated from scoring**: score runs run in parallel and are used for HV only; wall-clock numbers come only from
  `results/raw/v2_timing/` (2 seeds per method, 1 worker, 1 thread, GPU for BoTorch).


## 2026-11-17 — BoTorch speed investigation (profiling) and final run layout
Profile (`scripts/profile_botorch.py`, results in `results/summary/v2/diagnostics/profile_{gpu,cpu}.jsonl`), seconds per BO iteration on saved data:
GPU (idle, fp64): easy q=1 3.2 s (100 obs) / 6.2 s (200); easy q=5 14.7 / 24.8; medium q=1 7.7 / 6.6; medium q=5 17.8 / 16.3.
For q=1 the GP fit dominates (1.7-6 s), acquisition optimisation is 1.3-1.5 s, Pareto partitioning < 0.3 s. For q=5 the sequential
acquisition optimisation dominates (11-20 s) because qLogEHVI with pending points scales exponentially in the batch dimension.
CPU, 1 thread: q=1 12-23 s per iteration, q=5 medium 284-392 s per iteration -> CPU is not viable for q=5.
* **q>1 is optimised sequentially (greedy)**, `optimize_acqf(..., sequential=True)`, BoTorch's standard setup; this was already the
  code path of all runs (the joint q=5 optimisation was never used).
* **n_links** is handled by continuous relaxation (the dimension is rounded and canonicalised by `to_x`), cost 1.5 s per q=1 iteration on medium.
  `optimize_acqf_mixed` over the 4 values costs 5.5 s per iteration (3.6x more); not used.
* **Duplicate proposals**: when the acquisition proposes an already simulated design it is answered from the cache (no simulation
  spent) and the loop retries with a new random seed. One easy q=1 run (seed 1) had 72 such retries. Behaviour unchanged, counted as `n_dup`.
* **Scheduling**: the first parallel attempt oversubscribed the CPU (32 workers on 24 cores) and the GPU (fp64 on a consumer card):
  runs were 5-7x slower than solo. Rule from now on: total worker processes <= 24, BoTorch on the GPU only.
  CUDA MPS (user-level daemon, `CUDA_MPS_PIPE_DIRECTORY` in /tmp) works here: 70-sim easy q=1 runs, throughput 32 runs/h solo,
  47 (4 workers) and 49 (8 workers) without MPS, 161 (8) and 202 (16 workers) with MPS. Kept: 16 GPU workers with MPS.
* The first `results/summary/v2` easy pass (qLogNEHVI, 12-way CPU) is HV-only and renamed `botorch_nehvi_*`.
* Solo re-timing on easy (GPU, MPS daemon running, 1 worker): q=1 662 s (earlier solo run 678 s, same HV 1.012), q=5 585 s.
* Easy q=1 seeds 0-5 were produced under the same code before the final launch (the GPU contention changed only their wall-clock).

## 2026-11-17 — numpy vs pymoo NSGA-II gap: bound handling (non-test seeds 100-123, default operators, 200 sims)
`scripts/ga_bound_ablation.py` (`results/summary/v2/diagnostics/ga_bound_*.csv`). HV mean (SE): easy numpy clip 0.9355 (0.006), numpy with bounded operators 0.9221 (0.006),
pymoo bounded 0.9234 (0.005), pymoo with numpy-style unbounded SBX + clip 0.9374 (0.005). Medium: 0.8446, 0.8344, 0.8380, 0.8525.
Swapping the bound handling moves each implementation by the same ~0.013 (easy) / ~0.010-0.015 (medium); the two bounded variants agree, the two clipped variants agree.
Clipping puts designs exactly on a bound (final-front share on a bound, easy: 3-10% per variable with clip, 0% with bounded operators).
On test seeds 0-9 the pop-20 gap was larger (0.944 vs 0.900) than this mechanism (0.013); not explained by it, reported as is.


## 2026-11-18 — BoTorch on medium: scored point != simulated design (found, fixed, kept as ablation)
* **Finding.** The first medium BoTorch runs optimised the acquisition over a continuous relaxation of `n_links` with inactive link
  variables free, and canonicalised only after the proposal. At a stalled state (seed 4, 60 obs) log-qLogEHVI was -1.63 at the relaxed optimum
  but -15.70 at the canonical design that was actually simulated. Consequences: 95-99% of q=1 proposals had n_links = 2, HV stagnated
  (q=1 seeds 0/4/6 final HV 0.75/0.65/0.72 vs random ~0.81), and the flat acquisition made L-BFGS-B line searches run to their limits
  (maxiter 200 x maxls 20 per batch; up to ~8000 acquisition evaluations per BO iteration), which looked like hangs (runs stuck >1.5 h at 20-40 sims).
* **Fix (main BoTorch method, medium).** `optimize_acqf_mixed` with one `fixed_features_list` entry per n_links in {2..5}; each entry fixes
  n_links and every inactive link length/width at its canonical value (`methods.lib.fixed_features_for`), so the acquisition is optimised
  over ACTIVE dimensions only and the scored point is exactly the design simulated. No rounding inside the model. q>1 stays sequential greedy.
  Easy has no variable links: its runs are unchanged.
* **Ablation kept, labelled `botorch_relaxed_q1`** (medium, q=1, test seeds 0-4): the old behaviour. Reported separately as a pitfall for C4
  (conditional/variable-topology spaces), not as the main BoTorch result. Seeds 0 and 4 come from the original runs (identical code path).
* **All medium BoTorch main runs (q=1, q=5, 10 seeds) are rerun with the fix.** The earlier medium q=5 results (relaxed handling) are kept
  in `results/summary/v2/legacy_relaxed_medium/` and are not used for headline numbers.
* **Audit** (`tests/test_scored_equals_simulated.py`, all pass): gp_bo, sa_nsga2 (surrogate inputs), the re-evaluation step (own-surrogate inputs),
  random, numpy NSGA-II, and pymoo NSGA-II only ever score / simulate canonical designs. pymoo individuals keep neutral (inactive) genes but receive
  the fitness of the canonical design, so there is no mismatch of this kind (neutral genes only add redundant genotypes). BoTorch mixed: the
  acquisition is scored only at canonical points (tested on every recorded acquisition input); BoTorch relaxed: mismatch present (tested, documented).
* A bounded `timeout_sec` on the GP fit was tried while chasing the hang and removed again (not the cause; kept runs deterministic).

## 2026-11-18 — pymoo NSGA-II re-tuned with bound handling in the grid
`bound_mode` in {bounded (pymoo operators), clip (unbounded SBX + clip, as numpy)} added to the pymoo tuning grid (48 configs x 5 tuning seeds
100-104, `results/summary/v2/<regime>_pymoo_ga_tuned.json`). Chosen: easy pop 10, eta 5/5, pm x3, **clip** (tuning HV 0.9815); medium pop 20, eta 5/5, pm x3, **clip** (0.8689).
Old tuned config and its test runs are in `results/summary/v2/legacy_pymoo_tuned_v1/`. `pymoo_tuned` test runs are rerun with the new config.
This is the main NSGA-II comparison (library implementation, tuned on tuning seeds only). The unpaired numpy-vs-pymoo estimate is in the Checkpoint 1 report.

## BoTorch behaviour on a duplicate proposal (exact)
Proposal -> `to_x` (canonical) -> `SimBudget.evaluate`. If the canonical design was already simulated: no simulation is spent, `n_dup += 1`,
the cached objectives are returned and the loop starts the next iteration (GP refit on the same data with a new torch seed `seed*100003+it`
and a new Sobol seed, i.e. a retry with different random restarts). There is NO cap on consecutive retries other than the global loop limit
(50 x budget iterations) and NO fallback, except when `optimize_acqf` raises (then a random design is proposed, counted in `n_acq_fail`).
Retries = n_dup (one per duplicate proposal). Numpy ParEGO / SA-NSGA-II exclude already simulated designs from their candidate sets (so n_dup = 0 by construction);
GAs get duplicates from cloned children (answered from the cache, no simulation spent, no retry needed).

## 2026-11-17 — Normalisation / cross-regime metric: PROPOSED, NOT FROZEN
See `robot_arm_bench/metrics_v2.py` and the Checkpoint-1 report. Raw hypervolume under the existing protocol is kept. Nothing in
`protocol.py` changes until approved; the approval and final definition will be logged here.

## Deferred to Phase 2
* Smooth companion objective for `reach_miss` (for surrogates only).
* Measured MuJoCo costs replacing the projected 0.02 / 1 / 30 s costs.

## 2026-11-19 — botorch_relaxed_q1 ablation: seeds 1-3 stopped
Seeds 1, 2, 3 of the relaxed ablation were stopped by hand after 3 h 02 min at 20, 40 and 30 of 200 simulations (progress logs in
`results/summary/v2/progress/`), reproducing the stall seen earlier (flat acquisition, L-BFGS-B line searches running to their limits). Seeds 0 and 4
completed (original runs). The ablation is therefore reported as: 2/5 seeds completed, 3/5 stalled with the sims reached. Stalling is itself part
of the pitfall finding. The 10 main medium BoTorch runs (q=1, q=5; mixed fix) all completed.

## 2026-11-19 — Isolated timing and reproduction (Checkpoint 1)
* Timing runs: seeds 0-1, one worker, one thread, nothing else running, BoTorch on the GPU (no MPS), `results/raw/v2_timing/`. Only these give wall-clock numbers.
* Reproduction (`results/summary/v2/reproduction_check.csv`): all 46 non-BoTorch runs reproduce the score runs bit-for-bit (designs and objectives). BoTorch: easy qLogEHVI q=1
  reproduces bit-for-bit on both seeds (GPU). Not identical (10 of 12 BoTorch runs besides easy q=1): easy qLogEHVI q=5 (diverge at sim 100/85), medium q=1 (191/167), medium q=5 (175/160),
  and the nehvi extras (diverge at sim 20, the first BO step). Explanation (not separately verified): nehvi score runs ran on CPU under contention, timing runs on the GPU;
  q=5 and medium score runs ran 16-way under CUDA MPS where GPU float64 reductions are not deterministic, and small differences are amplified by the BO loop.
  Final HV differs by -0.0015 to +0.0125 (timing minus score) between the paired runs (within seed-to-seed spread), ranking unaffected. HV from score runs is used for headline numbers.
* Simulator time is ~3-4 s per 200 simulations for R1/R2, so wall-clock is almost entirely method overhead; cost-aware conclusions need the Phase-2 measured MuJoCo costs.
* A test fixed (`test_library_methods_budget_init_unique` used a stale name); `pytest.ini` now excludes backups/ and results dirs. 33 tests pass.

## 2026-11-19 — Metrics frozen (definition), BoTorch robustness, EHVI vs NEHVI, MPS nondeterminism
* **Metrics.** Frozen in `robot_arm_bench/protocol.py` (backup `backups/phase1/protocol_v2.py`): primary = HV gap to a reference front built from the union of all methods'
  raw runs per instance; secondary = IGD+; raw HV at the protocol reference points kept; log-HV dropped. The reference front is rebuilt once at the end of Phase 4
  (after all methods incl. LLM arms) and every gap is recomputed then; gaps from partial pools are provisional. Normalisation constants and reference points are unchanged.
  Rationale: gap is comparable across regimes (in [0,1]); the Checkpoint-1 ranking check showed gap and IGD+ rank methods as raw HV does up to adjacent swaps.
* **BoTorch failure handling (replaces the random fallback).** The Checkpoint-1 runs counted 91 acquisition failures that fell back to random designs (easy q=5: 56, medium q=1: 23, q=5: 11, easy q=1: 1).
  Failures did not reproduce in solo runs (easy q=5 seed 1, 200 sims: 0 logged), so the likely cause is the 16-way CUDA-MPS load (not verified); every exception is now logged with its traceback
  (`<tag>.failures.jsonl`). New rules: GP fit failure -> refit with Cholesky jitter 1e-6 then 1e-4 (BoTorch already retries random hyper-parameter restarts); acquisition failure -> up to 3 attempts with fresh raw samples/restarts;
  then the acquisition's next-best candidates (score a 4096-point Sobol pool of canonical designs, take the best unsimulated); duplicate proposals: at most 20 consecutive all-duplicate retries, then the same
  next-best-candidate rule. Never a random design (counter `n_random_fallback` is 0 by construction; if everything fails the run raises). Counters per run: n_acq_fail, n_fit_fail, n_fit_recovered,
  n_acq_pool, n_dup_cap_pool, n_dup_retry. Tests: `tests/test_botorch_robustness.py`. All BoTorch main runs are rerun with this code; the Checkpoint-1 BoTorch runs are in `results/summary/v2/legacy_botorch_v2code/` (not used for headline numbers).
* **EHVI vs NEHVI as a tuned hyper-parameter.** Compared on tuning seeds 100-104 per regime (q=1 and q=5, standard acquisition settings for both; the earlier easy NEHVI runs used lighter settings 8/128/64 and are legacy).
  Decision rule: the acquisition with the higher mean HV@200 on tuning seeds becomes the main BoTorch method for that regime/q; test seeds are only run afterwards. Rationale and outcome appended below when known.
* **GPU nondeterminism under MPS.** BoTorch runs on the GPU in float64. Under CUDA MPS with many concurrent clients (and between GPU and CPU) float64 reductions are not bitwise reproducible, so repeated BoTorch runs with the same seed can diverge
  after tens to ~190 simulations (Checkpoint 1: 10 of 12 re-run BoTorch runs diverged; easy q=1 reproduced bit-for-bit). Final HV stayed within seed-to-seed spread. Statement for the paper's reproducibility section: BoTorch results are
  reproducible in distribution, not bitwise; CPU-only methods are bitwise reproducible.
* **Phase 2 evaluators added** (`robot_arm_bench/mujoco/`: planar R1/R2 `arm.py`, R3 `spatial.py`, R4 `grasp.py`). MuJoCo constants live in those modules (TAU_LIMIT, PENALTY, rated torque); `protocol.py` metric definitions and bounds machinery are unchanged.

## 2026-11-19 — EHVI vs NEHVI decision (tuning seeds 100-104, HV@200, ref 1.1; `results/summary/v2/tuning_acq_compare.csv`)
| regime | q | EHVI | NEHVI | NEHVI - EHVI | NEHVI better in |
|---|---|---|---|---|---|
| easy | 1 | 1.0188 | 1.0398 | +0.0210 | 5/5 |
| easy | 5 | 1.0243 | 1.0401 | +0.0158 | 5/5 |
| medium | 1 | 0.8979 | 0.9048 | +0.0069 | 4/5 |
| medium | 5 | 0.9029 | 0.9048 | +0.0020 | 3/5 |
Rule (set before running): the acquisition with the higher mean tuning HV is the main method. NEHVI wins every cell, so **qLogNEHVI is the main BoTorch method**; qLogEHVI stays as a baseline on test seeds too.
Easy differences are clear (5/5 seeds); medium differences are small (sd 0.003-0.009 over 5 seeds) and not statistically separated, the decision follows the pre-set rule, not a significance test.
Isolated timing, medium, 200 sims, seed 100, MPS daemon on: NEHVI q=1 39.7 min vs EHVI 32.3 (+23%); NEHVI q=5 31.8 vs EHVI 31.2 min (`results/raw/v2_timing_nehvi/`). Affordable; test runs for both on 10 seeds (`scripts/launch_bo_test.sh`).
All 40 tuning runs (16-way MPS) logged 0 exceptions (`*.failures.jsonl` empty): 0 GP-fit failures, 0 acquisition failures, 0 random fallbacks. The per-run recovery counters
(n_dup_retry, n_dup_cap_pool, ...) were not saved in the tuning-run sidecars (only n_dup, n_acq_fail were); `scripts/run_benchmark.py` now saves all counters, from the test-seed runs on.
Duplicates in the tuning runs (n_dup): easy EHVI q=1 seed 102: 318, medium EHVI q=1 seed 101: 39, easy EHVI q=5: 11/5/2/1/0; NEHVI runs: 0. The 20-retry cap then next-best-candidate rule was active for these runs.
The earlier fallbacks (91 in the Checkpoint-1 runs) did not recur in 40 runs under the same 16-way MPS load, so their cause remains unidentified (the Checkpoint-1 runs kept no tracebacks).

## 2026-11-20 — BoTorch test-seed outcome (EHVI vs NEHVI, 80 runs, easy+medium, seeds 0-9, 200 sims, 16-way MPS)
HV@200 (ref 1.1, mean ± 95% CI): easy NEHVI q5 1.039±0.002, q1 1.038±0.002, EHVI q5 1.024±0.004, q1 1.018±0.003; medium NEHVI q1 0.903±0.011, q5 0.902±0.008, EHVI q1 0.899±0.006, q5 0.891±0.014. NEHVI is the main BoTorch method (as decided on tuning seeds); on medium its advantage over EHVI is within the CI. SA-NSGA-II (0.908) is not beaten by BoTorch on medium.
Failure counters (`results/summary/v2/botorch_fallback_counters.csv`): 0 acquisition failures, 0 GP-fit failures, 0 pool fallbacks, 0 duplicate-cap events, **0 random fallbacks** in all 80 runs; only n_dup_retry occurred (EHVI q1: easy 6, medium 2). The Checkpoint-1 fallback cause remains unidentified (no tracebacks were kept then; it did not recur in 120 runs). The robustness chain (retries, jitter, pool; tested in tests/test_botorch_robustness.py) stays in place.
Gaps/IGD+ shown in `metrics_v2_proposal.csv` are provisional (partial reference pool); final rebuild at end of Phase 4.

## 2026-11-20 — Scope and timeline cut (Checkpoint 2 approved)
Final report due Dec 4; experiment freeze Nov 30. Core scope: C1 regime map, C3 surrogate trust, C5 LLM designers. C4 only if C1 and C3 finish by Nov 27. **Dropped: C2 and the conditional generative model** (removes the generative+surrogate-filter arm and the winner-predictor from Phases 3-5). C1 runs the reduced compute plan (~52 GPU-h) of CHECKPOINT2.md §8. Timeline is in CLAUDE_CODE_PROMPT.md.

## 2026-11-20 — MuJoCo bounds check and FROZEN bounds/normalisation (R1-R4)
Check (`scripts/bounds_check.py`; 1000 random designs + 2 NSGA-II runs of 300 sims, pooled Pareto set; flag = >20% of Pareto designs within 2% of a design-variable bound; `results/summary/v2/phase2/bounds_check_*`). Backups of the evaluator files: `backups/phase2b/{arm,spatial,grasp}_v1.py`.
| regime | before | change | after (final check) |
|---|---|---|---|
| easy_mj | flag: base_x upper (21.9%) | none. Widening to 0.30 moved the edge (64% at the new bound): the shoulder cannot sit inside the target workspace (starts at x=0.15). Kept 0.20 (toy-regime bounds, comparable). | base_x 21.9% at 0.20, accepted as a physical limit |
| medium_mj | flags: l4, l5 (62%, 71%), w3-w5 (32-72%) lower bounds | link min 0.08 -> 0.05 m, tube width min 0.02 -> 0.012 m | l3-l5 and w3-w5 still flagged (22-78%): the far links of 3-5-link designs want to be as light as possible; 5 cm / 12 mm (1.5 mm wall) are the smallest physically sensible sizes, so these remaining flags are accepted |
| spatial | 22.2% invalid (actuator_limit); flags l3, w3, t3, l_wrist (25% at upper), s3, s_wrist | RATED_TORQUE 45 -> 70 N m; l3,l4 min 0.10 -> 0.05; w3,w4 min 0.03 -> 0.02; t3,t4 min 1.0 -> 0.8 mm; s3,s4,s_wrist min 0.6 -> 0.4; l_wrist max 0.25 -> 0.35 | invalid 7.9% (1000) / 7.2% (3000, normalisation sample); remaining flags w3, t3, t4, s4 = lightness corners (accepted); l_wrist no longer flagged |
| gripper | flags: opening lower (68%), grip_force lower (90%) | none. Both are monotone-cost corners: footprint grows with opening and mass with force, so the low-cost end of the front always sits at the bound; a trial widening to force 0.5 N gave fail rate 100% (force sweep 0.5/1/2/4/8/20 N: 1.00/0.75/0.52/0.13/0.08/0.10), i.e. only degenerate designs | unchanged, accepted |
Spatial invalid share target (~10%) met. Frozen normalisation (3000 random valid designs, seed 999; `robot_arm_bench/protocol.py::MJ_BOUNDS`, `configs/frozen/`): see protocol.py. Note R2's torque ideal is ~0.05 N m (a 5 cm two-link arm), so torque is very stretched in normalised space; this follows the frozen rule (0.9 x min).
Also: handbook baseline replaced by a fair instance-aware sizing (`robot_arm_bench/handbook.py`, v1 in backups/phase2b); crossover table now shows "never" instead of inf, with an explanation per pair (`results/summary/v2/crossover_*.csv`, NEHVI timing: measured on medium, EHVI overhead used as proxy on easy); round-2 feedback files written for the 9 easy_named chat runs (`scripts/llm_feedback_files.py`). The chat-study comparators in llm_study/scores/ were computed with the v1 handbook and are stale until `scripts/llm_study/replies_score.py` is rerun.

## 2026-11-23 — C1 main MuJoCo runs launched (Option B), GP warm start NOT used
Launch 2026-11-23 15:32 (`scripts/launch_c1.sh`, output `results/raw/main/`). Option B: BoTorch qLogNEHVI q=1 and q=5 to 500 sims on the headline instance (10 seeds); q=1 only, 200 sims, 5 seeds on instances i1-i7; random / pymoo tuned / GP-BO / SA-NSGA-II to 500 sims (10 seeds headline, 5 on others). Order: headline instance of all regimes first. GA tuned on the headline instance with tuning seeds 100-104 (pymoo grid as before, 200 sims, `results/raw/main/<regime>_pymoo_ga_tuned.json`), one config per regime. Stop rule: `scripts/c1_deadline.sh` stops the queue cleanly at 2026-11-26 12:00 (resume-safe); missing runs are reported. Worker budget: 16 GPU (MPS) + 8 CPU = 24.
Warm start of GP hyper-parameters (`warm_start=True` in `botorch_bo`, variants `botorch_nehvi_q{1,5}_ws`): implemented, tested on easy_mj, 100 sims, 3 seeds, 16-way loaded machine: HV warm 0.983 vs cold 0.971 (seed spread ~0.02, i.e. within noise); overhead 907 s vs 939 s (-3%). The saving is negligible (the acquisition optimisation dominates, not the fit), so the main runs use COLD fits: one code path for 200- and 500-sim runs. The warm option stays in the code, unused.
Smoke tests (`results/raw/smoke_c1/`): BoTorch NEHVI q1/q5 ran on all four MuJoCo regimes including n_links handling (medium_mj, spatial), the noisy gripper, and BO iterations on spatial (45 initial designs + 10). MuJoCo "unstable QACC" warnings appeared in some gripper evaluations during GA tuning (physics blow-up on extreme designs); to be counted in the analysis.

## 2026-11-23 - C5 is chat-only, no API (user decision)
The C5 LLM study uses the Claude, ChatGPT and Gemini chat apps (prompts pasted by hand); no API client (`robot_arm_bench/llm/`) is written and no cost cap applies, so the earlier API cost estimate (`results/summary/v2/phase2/c5_cost_estimate.csv`) is void. Chat runs are logged in `llm_study/replies/log.csv`. Caveat for the write-up: chat runs are LESS CONTROLLED than API runs (app-side system prompts, possible hidden tool use, thinking mode and model version chosen by the app, no temperature/seed control, 3 reps per cell). Added: round-2 feedback files for easy_obfuscated and medium_named (`scripts/llm_feedback_files_r2.py`; obfuscated files contain only x1..x5, f1..f3, yes/no non-dominated, and the verbatim request), and the warm-start study (`scripts/llm_warmstart.py`, `results/raw/llm_warmstart/`; LHS controls = C1 headline runs, seeds 0-2).

## 2026-11-24 - C1 pace check (8 h) and user-approved cuts; partial checkpointing; BoTorch cost is a C1 finding
Pace at 8 h (Nov 23 23:35) and at 20 h (Nov 24 12:11): BoTorch qLogNEHVI cost per run grows steeply with the number of simulations (cumulative time ~ n^1.5-2.7). Measured/extrapolated per 500-sim run: spatial (22-D, 3-D arm) q=1 about 20+ h, q=5 about 11 h; medium_mj q=1 about 14-16 h, q=5 about 9.5 h; easy_mj q=1 about 8 h, q=5 about 7 h; gripper about 4 h. At the original plan (10 seeds, q1+q5, all regimes, plus instances) the BoTorch queue would end at roughly Nov 27-28, i.e. after the Nov 26 12:00 stop. **Finding, not a gap:** BoTorch at 500 sims in 12-22 design dimensions is infeasible within our compute budget (24 cores, one GPU, 3 days); this is reported as a C1 result (wall-clock crossover), not hidden.
User-approved cuts (2026-11-24): (a) spatial headline BoTorch at 5 seeds (0-4) for q1 and q5 (seeds 5-9 not run); (b) freed workers go to medium_mj, then easy_mj; easy q=5 drops to 5 seeds only if needed; (c) BoTorch instance runs (i1-i7, q=1, 200 sims, seeds 0-4) for easy_mj and gripper only, lowest priority after all headline runs; medium_mj and spatial instances run the CPU methods only; whatever finishes by the stop (Nov 26 12:00, `scripts/c1_deadline.sh`, unchanged) counts. Mechanism: `scripts/c1_scheduler.py` reserves/cuts not-yet-started jobs through lock files (content 'reserved'/'cut') and fills a 16-run GPU cap in priority order (log `results/raw/main/sched.log`). Runs already in flight in the old pools were left running.
Partial checkpointing (runs launched after 2026-11-24 12:15): `SimBudget` (robot_arm_bench/evaluator.py; backup backups/phase2d/evaluator_v1.py) writes X, F, per-sim wall-clock and simulator time every 25 sims to `<run>.npz.partial.npz` (atomic tmp + os.replace); `scripts/run_benchmark.py` sets the path and the scheduler hand-over of reserved locks (backup run_benchmark_v8.py). Analysis uses every run's curve up to the budget it reached and reports per run how far each BoTorch run got. Runs launched BEFORE this change (the in-flight pools: easy_mj, medium_mj, spatial, gripper headline runs started earlier) have no partial file; if one is stopped at the deadline it yields no curve (those are lost, and are reported as missing).
Consequence for the write-up: BoTorch results at 500 sims exist for the headline instance only, with n_seeds per regime reported (spatial 5, others up to 10 as completed); at 200 sims and on instances i1-i7, BoTorch only for easy_mj and gripper.

## 2026-11-24 - C5 round-2 controls (chat runs)
Round 2 (feedback) replies exist for easy_named, easy_obfuscated and medium_named (27 files, all parsed: 20/25 designs each, 0 malformed, 0 repairs, 0 exact repeats of round-1 designs, regex scan found no tool/code markers; near repeats within 0.05: mostly 0-2 per file, GPT easy_obfuscated 12-13 of 20). Scoring (`scripts/llm_study/replies_score_r2.py`, v1 in backups/phase2c/) now includes a RANDOM CONTROL: feedback effect = HV(round 1 + round 2) minus HV(round 1 + N random designs; 30 draws from a 600-design shared random pool per evaluator), plus round-2-alone vs round-1-alone HV, novelty (share within 0.05 of a round-1 design; share entering the run's own front) and conventional methods (BoTorch qLogNEHVI, SA-NSGA-II, tuned GA, LHS) at N and 2N. n=3 per cell: CIs are descriptive; pooled Wilcoxon (n=9 runs) is exploratory (runs are not independent). Results: `llm_study/scores/numbers.md`. The round-1 numbers.md is backed up in backups/phase2c/. MuJoCo easy comparators are filled in when BoTorch easy_mj has >= 5 headline seeds (figure redrawn then).

## 2026-11-24 — C3 weighted-conformal settings and extra metrics, pre-specified BEFORE the 10-seed results
Fixed after seeing only the seed-0 pilot (n=1, discarded; kept in results/summary/c3_old_prelim/), not any 10-seed result:
1. Calibration set = 500 random held-out designs per (regime, seed) (was 100). CHANGED the same day, before any result was written up: first drawn from the other seeds' C1 random runs (shared pool, overlap between seeds; results kept in results/summary/c3_poolcal_v1/, not used), now 500 FRESH uniform-random designs per (regime, seed), simulated for C3 (cached in results/summary/c3/cal/) from the seed stream [8675309, regime_index, seed], disjoint from all training, test, tuning and run seeds; never the shared initial design. Calibration sets are independent across seeds.
2. Density-ratio model = class-balanced logistic regression on (u, u²) of the normalised design variables, 5-fold cross-fitted over the chosen designs (unchanged).
3. Weights clipped at the 99th percentile of the pooled calibration+test weights (the earlier fixed 0.01–100 clip is dropped). No other weighted-CP variant in the main table.
4. Effective sample size of the calibration weights reported next to every weighted-CP number.
5. AUROC reported with the median absolute error (fraction of objective range); marked uninformative (†) where the median error is below 1% of the range.
6. Added "sequential" setting (n_train=100 table): surrogate trained on a run's own first 100 designs, tested on its next 50 chosen designs, per optimiser; same calibration pool and shift model.
Also: initial LHS designs excluded from "chosen" sets; early/late halves reported. Backups: backups/phase2e/.

## 2026-11-26 to 2026-11-29 — C1 completion, stop rule, reference front
- 2026-11-26: the Nov 26 12:00 stop timer was disarmed on request; new hard stop Nov 29 18:00. Phase-3 scheduler (≤8 concurrent GPU jobs, checkpointing) ran spatial BoTorch headline seeds 5–9 (q1, q5, 500 sims) and 70 medium_mj BoTorch q1 instance runs (i1–i7, seeds 0–9, 200 sims); all 80 jobs finished (rc=0) by 2026-11-27 00:42, before the timing runs. This restores spatial to 10 seeds (reverses the 2026-11-24 spatial cut) and supersedes the "spatial 5 seeds" and "medium instances cut" entries of 2026-11-24.
- 2026-11-28 18:00: isolated timing runs (one job at a time, nothing else on the machine, seed 0, 200 sims, 6 methods × 4 tasks, BoTorch on the GPU without MPS) started and finished at 21:59; they were not stopped. No run had to be stopped at a checkpoint at the Nov 28 18:00 rule (none was running).
- 2026-11-25: the five attempt-1 BoTorch failures (GPU out-of-memory under 16+ concurrent jobs) were re-run to completion (500 sims); failure table results/summary/botorch_failures.csv.
- 2026-11-29: REFERENCE FRONT REBUILT (the one planned rebuild, protocol): per task, the non-dominated set of the union of every evaluated design of the final headline runs (6 methods: BoTorch q1, q5, GP-BO, SA-NSGA-II, tuned GA, random; 10 seeds; all budgets), in normalised space. Timing runs, instance runs and the LLM arms are NOT in the union (on the user's instruction); the provisional gaps computed from partial pools on 2026-11-26 are superseded.
- Reproduction (timing seed 0 vs headline seed 0, first 200 sims): 23 of 24 (task, method) pairs identical bit for bit (designs and objectives). Spatial tuned GA differs in the last (200th) design only (population truncated at the 200-sim budget vs a full generation in the 500-sim run); HV@200 unchanged.

## 2026-11-29 — isolated gripper_slow timing (seed 0, 200 sims, tuned settings)
All six jobs ran one at a time (15:33–16:32), none skipped (skipped.txt absent). Order: random, GA-tuned, SA-NSGA-II, BoTorch q5, BoTorch q1, GP-BO.
**Isolation breach:** at 16:25 an unrelated Isaac Sim job (`assemble_car5.py`, ~5.6 cores, not part of this project) and TeamViewer started on the machine. It overlapped the last ~2 min of BoTorch q1 and all of GP-BO. Effect seen in the data: sim time/eval 244 and 247 ms-per-… (total 244/247 s) vs 218–241 s for the clean runs; q1 overhead 946 s vs 874 s in the fast-gripper isolated run, GP-BO overhead 6 s vs 4.8 s. The q1 and GP-BO slow-gripper numbers are therefore flagged "partly contended". Random, GA, SA-NSGA-II, q5 were clean.

## 2026-11-29 — C3 re-simulation gap: predicted objectives clipped at the ideal point
Unclipped surrogate means extrapolate below the ideal point (0 after normalisation), which inflated predicted HV above the 1.1^3 = 1.331 box (medium_mj deep ensemble up to ~7). Predicted objectives are now clipped at 0 before predicted HV; true HV is unchanged. `scripts/c3_resim_clip.py` recomputes all 80 units -> `results/summary/c3/c3_resim_clipped.csv` (old unclipped values kept as columns); true HV matches the old `c3_resim.csv` to 1e-16 (first run without OMP_NUM_THREADS=1 did not reproduce it exactly: kept as `c3_resim_clipped_threaded_firstrun.csv`, not used). Study script patched (`backups/phase2e/` holds the prior version). Ratios in FINAL_NUMBERS.md updated.

## 2026-11-30 — EXTRA EXPERIMENT (user-approved exception to the Nov 30 freeze): feasibility-aware BoTorch on spatial
Question: does modelling validity separately fix BoTorch's weakness on spatial (headline q=1 is +0.060 / +0.084 worse than the tuned GA at 200 / 500 sims; the GP sees the fixed PENALTY3 objectives of the ~7% invalid designs)?
Variant `botorch_nehvi_q1_feas` (`methods/feas.py`, registered in `methods/lib.py` LIB_METHODS and `scripts/run_benchmark.py` VARIANTS; pre-change copies in `backups/feasibility/`): objective GPs on valid designs only; feasibility GP on all designs with latent labels +1/-1 (GP regression on labels as a cheap GP classifier, P(valid) = P(latent>0)); qLogNEHVI with the feasibility GP as an outcome constraint = acquisition weighted by P(valid). Invalid designs still count as simulations. Same LHS start (initial_design, seeds 0-4), 200 sims, cold fits, same BoTorch settings as the headline. Output `results/raw/feas/` (a 52-sim smoke test is in `results/raw/feas_smoke/`, not used). Max 5 concurrent GPU jobs, nothing else heavy. Compared paired with headline BoTorch q=1 and tuned GA, same seeds. This is an exploratory 5-seed ablation, not a headline method; it does not replace any C1 number.

**Outcome (2026-11-30, runs finished 03:54, 5/5 seeds, 0 duplicates, 0 acquisition/fit failures).** HV gap @50/100/200: feasibility variant 0.265/0.173/0.120, headline BoTorch q=1 0.323/0.259/0.220, tuned GA 0.311/0.246/0.181. Paired at 200: vs headline -0.100 ± 0.055 (5/5 seeds better), vs tuned GA -0.062 ± 0.080 (4/5 seeds; CI includes 0). Invalid share after the LHS start: 8.8% (variant) vs 8.3% (headline) vs 4.6% (GA), so the variant did NOT avoid invalid designs (the classifier gave P(valid)~0.98 on proposals that were invalid). Overhead per sim 64 s vs 106 s headline (5 vs 8-16 concurrent jobs, not like for like). The gain is attributed to fitting objective GPs on valid designs only, not separated from the constraint (no ablation run). n=5, minimum exact Wilcoxon p = 0.0625. Numbers: FINAL_NUMBERS.md section 11; figure figs/fig_feasibility.{png,pdf}.

## 2026-11-30 — FEASIBILITY FOLLOW-UP PART 2 (user-approved): n=10 for the variant, plus ablation
A) `botorch_nehvi_q1_feas` seeds 5-9 (same code, same LHS starts as headline), to reach n=10. B) ablation `botorch_nehvi_q1_validonly` seeds 0-4: objective GPs on valid designs only, plain qLogNEHVI, no classifier / P(valid) weighting (`use_classifier=False` flag added to `methods/feas.py`; backups in `backups/feasibility/`). Invalid designs still count as simulations. Run order A then B via `scripts/launch_feas2.sh`, 5 workers, CUDA, checkpointing on. Started 2026-11-30 12:3x. Note: an unrelated project job (another job on the same machine simulator, ~1.8 GB GPU, ~48% GPU util at launch) was running on the machine, outside this project's control; overhead-per-sim comparisons are therefore again not clean.

Note 2026-11-30 (renders): `scripts/render_hero.py` produced explainer images only (no optimisation, `robot_arm_bench/` untouched), CPU software GL (Mesa llvmpipe) so the GPU used by the feasibility runs was not touched. Output: `results/summary/renders/`, `renders.zip`.

## 2026-12-01 — Feasibility follow-up part 2: outcome (user-approved freeze exception)
- A (variant seeds 5-9) finished ~16:40 on 2026-11-30, B (ablation `botorch_nehvi_q1_validonly`, seeds 0-4) finished ~19:38; 5 concurrent GPU jobs each; an unrelated job shared the machine for part of the time, so overhead numbers are not clean.
- Variant n=10 @200: gap 0.123 vs headline BoTorch 0.230 (better in 10/10 seeds, Holm p=0.004) and vs tuned GA 0.170 (better in 8/10, Holm p=0.027). Ablation (n=5) gap 0.169; seed 4 proposed invalid designs for 98% of its BO steps (gap 0.328); the other four seeds average 0.129 vs variant 0.098 on the same seeds. Ablation comparisons are exploratory (n=5, exact Wilcoxon min p=0.0625, uncorrected).
- Not re-run bit-for-bit: GPU BoTorch is nondeterministic; per-seed numbers re-derived from the saved raw runs by scripts/feas_report.py. Backups: backups/feasibility/feas_report_v2_n5.py, final_numbers_v4_pre_part2.py. Outputs: feas_*.csv, figs/fig_feasibility.{png,pdf}, FINAL_NUMBERS.md section 11.

## 2026-12-02 — FINAL-WEEK WORK (user-approved; GPU deadline Dec 3 08:00)
GPU order: A) ablation `botorch_nehvi_q1_validonly` spatial seeds 5-9 (scripts/launch_final_A.sh, 5 workers, CUDA, started 2026-12-02 11:17; `--tag _validonlyB`, results in results/raw/feas/runs) to reach n=10; B) ISOLATED rerun of gripper_slow timing for BoTorch q=1 and GP-BO, seed 0, 200 sims (scripts/launch_final_B.sh; gated to start only after A is done AND my CPU review checks are finished, output results/raw/timing_slow_v2/, old results/raw/timing_slow kept; replaces the "partly contended" q1/GP-BO values); C) optional trust-region BO with classifier, only if smoke-tested within 1 h. CPU read-only review checks (review_checks.md) run during A only; none runs during B.
- 2026-12-02 11:30 CPU review checks (items 1-8) finished: `results/summary/review_checks.md`, CSVs in `results/summary/review/`, scripts `review_metrics.py`, `review_gripper_noise.py`, `review_c3_joint.py`, `review_checks_md.py` (all read-only, CPU, no change to `robot_arm_bench/`; they ran while part A was on the GPU; an unrelated job with ~10 CPU processes was also running, load average ~27 on 24 cores, so part-A overhead per sim is contended again). Gripper k=64 re-evaluation of final fronts (471 designs) changes the method ranking (see review_checks.md item 6): flagged for the report, headline numbers unchanged.
- 2026-12-02 11:31 Option C smoke test PASSED within the 1-hour window: `botorch_nehvi_q1_tr_feas` (methods/feas.py; backups `backups/feasibility/methods_feas_v2_pre_tr.py`, `methods_lib_pre_tr.py`, `run_benchmark_pre_tr.py`) = TuRBO-style single trust region around qLogNEHVI + the feasibility classifier. The MORBO package (facebookresearch/morbo) is NOT installed, so this is NOT MORBO: box of side L (unit cube) centred on a random valid non-dominated design, L starts 0.8, doubles after 3 consecutive HV-improving proposals, halves after 5 non-improving ones, restarts at 0.8 when L < 0.03; the acquisition (and the pool fallback) is optimised inside the box. Smoke (CPU, spatial seed 0, 70 sims, results/raw/feas_smoke_tr/, not used): 25 BO steps, 0 failures, 0 duplicates, 1 invalid proposal; L expanded to 1.0 (full cube) by BO step 4 because early proposals kept improving HV, so within 25 steps the region did not constrain the search. Full run: seeds 0-4, 200 sims, 5 workers, `scripts/launch_final_C.sh`, gated to start after B (isolated gripper timing) finishes.

## 2026-12-02 — Follow-up CPU checks (user-approved; nice -n 19, GPU queue untouched)
1) Gripper noise-free scoring: `scripts/review_gripper_noisefree.py` re-evaluated every method/seed/budget (50/100/200/500) non-dominated set with k=64 (1,189 unique designs, 4 processes), noise-free reference front (172 designs), gaps/Holm in `results/summary/review/gripper_nf_*.csv`. `fig_regime_map` redrawn with the gripper row from these scores (`scripts/final_figures.py` patched, backup `backups/feasibility/final_figures_pre_nf.py`; the previous figure is kept as `figs/fig_regime_map_noisy_gripper.{png,pdf}`; `GRIPPER_NF=0` reproduces the old one). fig_crossover NOT redrawn: gripper crossover costs are based on noisy HV and marked as such in review_checks.md F1(c). C1 tables (`c1_gap_table.csv`, `c1_pairwise.csv`) unchanged.
2) Metric robustness list, 3) weighted-conformal unbounded intervals (`scripts/review_c3_conformal.py`), 4) `llm_study/replies/log_round2.csv` (round-2 dates from reply-file mtimes; `log.csv` untouched): all in `review_checks.md` (F2-F4). These ran while part A was on the GPU (load average ~33 on 24 cores because of the unrelated another job on the same machine job as well); they finished about 12:04, i.e. before B (isolated timing) can start, so B is not affected.

## 2026-12-02 (evening) final-week outcomes: A done, B contended, C running
- A finished (seeds 5-9 ablation, 200 sims). feas_report.py / final_numbers.py rerun at n=10 (backups in backups/feasibility/). Ablation vs variant not significant (gap200 0.155 vs 0.123, Holm p=0.13); vs headline Holm p=0.039; seeds 4 and 7 stalled on invalid proposals (98%, 61%).
- B ran 14:29-15:25 but was NOT isolated: an unrelated job (~12 run_csim processes, load 24 at start, 18-22 during BoTorch) was on the machine (see results/raw/timing_slow_v2/timing_start.txt). Results (BoTorch q=1 overhead 2319 s = 11.6 s/sim; GP-BO 6 s) are WORSE than the old contended values (946 s) and sim_time doubled (564 s vs 244 s). The old timing_slow values are therefore NOT replaced; v2 is kept as a contaminated record. A clean rerun needs the another job on the same machine job stopped.
- C started automatically after B (spatial seeds 0-4, tr_feas) and is running.

## 2026-12-03 B2: isolated gripper_slow timing rerun (user-approved)
- User approved stopping the another job on the same machine run_csim job. At 16:46 it was already gone (no run_csim / sw.py processes), so nothing needed to be killed. C had finished (finalC.done, 5 tr_feas seeds). Start state in results/raw/timing_slow_v3/start_state.txt (TeamViewer ~18% of one core and Chrome are the only non-idle processes).
- B2 = scripts/launch_final_B2.sh -> results/raw/timing_slow_v3/, one job at a time, process snapshots every 5 min in snapshots.txt.
- C finished (5 tr_feas seeds, 200 sims, ~2.8 h). TuRBO-style, not MORBO. Trust-region length was 1.0 (whole cube) in ~50-60% of iterations and 0.5 or lower otherwise, so the region constrained the search only part of the time. Result (n=5, exploratory, uncorrected): gap200 0.097 vs feas 0.123 (same seeds paired diff -0.022, p=0.125), vs headline -0.123 (5/5 seeds, p=0.0625 = minimum possible), vs tuned GA -0.084 (5/5, p=0.0625).
- B2 finished 17:09: clean (load ~1.0, only the benchmark process; snapshots in results/raw/timing_slow_v3/snapshots.txt). Sim time 214 s (BoTorch q=1) and 214 s (GP-BO) vs 218-241 s for the other isolated gripper_slow runs (slightly lower than the 235-245 s the user expected; the other runs: random 218, SA-NSGA-II 228, GA 235, q=5 241). BoTorch q=1 overhead 801 s (4.0 s/sim), GP-BO 6 s. Replaced the two contended runs (old files moved to results/raw/timing_slow/contended_v1/); timing_slow_v2 (contaminated) kept as record. Reran c1_crossover.py, final_numbers.py, final_figures.py (backups *_pre_timing_v3.py). Formula check BoTorch q=1 predicted 1088 s vs measured 1016 s (+7.1%); q=5 (not rerun) -14.5%.
- final_week.zip and figs_final.zip rebuilt 2026-12-03 in results/summary/ (figs_final = every figure in figs/, final style; the earlier figure prompt was already applied by scripts/final_figures.py).

## 2026-12-04 poster demo (read-only on results; no experiments, no GPU)
- Built poster_demo/ (index.html, demo.js, data.js, media/) via tools/export_demo_data.py. Only saved results were read; the 12 arm designs (6 easy, 6 medium, BoTorch q=1 seed 0) were replayed with the existing deterministic MuJoCo evaluator to record joint angles (asserted: miss and torque equal the stored F). No decision-chart script exists in the repo (scripts/make_decision_fig.py is absent); the decision logic was written from FINAL_NUMBERS.md / c1_pairwise.csv.
