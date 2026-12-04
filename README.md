# A Matched-Budget Benchmark of Bayesian Optimization, Surrogate-Assisted Evolution and LLM Designers for Robot-Arm Design

**Diana Nam, MIT 2.156 (AI and ML for Engineering Design), 2026.**

When does a learned surrogate pay off in rigid robot-arm design under a simulation budget? We compare random search, a tuned genetic algorithm (pymoo NSGA-II), GP-BO (ParEGO), surrogate-assisted NSGA-II and BoTorch qLogNEHVI (q=1, q=5) on four MuJoCo design tasks. Every method gets exactly the same number of true simulations, the same Latin-hypercube start and the same penalty for invalid designs; results are reported on 10 test seeds with exact paired Wilcoxon tests and Holm correction. Bayesian optimisation clearly wins when the design space is small and clean (easy task, 10 of 10 seeds at every budget), is tied with the tuned GA on the medium task, and **loses to it on the spatial task, where about 7% of designs are invalid, until feasibility is modelled separately** (HV gap 0.230 to 0.123, tuned GA 0.170). A cost-sweep shows the surrogate's overhead is repaid only above a break-even simulation cost: 1.07 s per simulation on the easy task, 113 s on the medium task, never on the spatial task. Off-the-shelf AI agents (chat apps) are studied as an exploratory arm only.

Poster demo: see `demo/` (an interactive page; GitHub Pages can serve it).

## Contents

| folder | what |
|---|---|
| `robot_arm_bench/` | task definitions (easy, medium, spatial, gripper), MuJoCo models, evaluators, penalty handling, hypervolume, frozen protocol (`protocol.py`) |
| `methods/` | `base.py` random, NSGA-II (numpy cross-check), GP-BO (ParEGO), SA-NSGA-II; `lib.py` pymoo NSGA-II and BoTorch qLogNEHVI/qLogEHVI; `feas.py` feasibility variant, valid-only ablation, trust-region variant |
| `configs/` | tuned GA configs (`tuned_ga/`), frozen normalisation bounds (`frozen/`), the frozen protocol (`protocol.json`) |
| `scripts/` | `run_benchmark.py` plus one script per figure/table (see the table below) |
| `results/summary/` | small CSVs/figures behind every number: `FINAL_NUMBERS.md`, `review_checks.md`, `review/`, `figs/`, `c1_*.csv`, `crossover_*.csv`, `feas_*.csv`, C3 tables |
| `llm_study/` | AI-agent prompts, saved replies, scoring outputs (exploratory) |
| `docs/` | `PROTOCOL.md` (frozen protocol), `DEVIATIONS.md` (every deviation and approved exception, dated) |
| `demo/` | placeholder for the poster demo |
| `release_assets/` | `raw_runs.zip` is attached to the GitHub Release, not committed |

## The four tasks

| task | design variables | what it adds | cost per simulation (measured, mean over 1,200 evaluations) |
|---|---|---|---|
| easy | 5 (3 planar links, widths, base x) | fixed topology, 30 targets, 1 kg payload; objectives reach miss, peak joint torque, tip sag | 61 ms |
| medium | 12 (up to 5 links) | variable number of links, shelf obstacle | 73 ms |
| spatial | 22 (up to 4 links, 3-D) | 3-D arm, ~7% of random designs invalid (fixed penalty objectives) | 66 ms |
| gripper | 5 | noisy objective (8 trials per evaluation), contact-rich grasps | 138 ms (gripper_slow variant: 1,124 ms) |

Objectives (all minimised): reach miss (share of 30 targets with no collision-free IK solution), peak joint torque (N·m, inverse dynamics along a min-jerk tour), tip sag (mm, analytic beam model). Invalid designs (collision at rest, torque over 60 N·m, ...) return a fixed penalty vector and still cost a simulation.

## Methods

random; tuned GA (pymoo NSGA-II, tuned once per task on tuning seeds 100-104); GP-BO (numpy ParEGO, cross-check); SA-NSGA-II (surrogate-assisted NSGA-II); BoTorch qLogNEHVI with q=1 and q=5. Extras on the spatial task (user-approved exceptions, `docs/DEVIATIONS.md`): `botorch_nehvi_q1_feas` (objective GPs on valid designs plus a validity GP as outcome constraint), `botorch_nehvi_q1_validonly` (ablation without the classifier), `botorch_nehvi_q1_tr_feas` (TuRBO-style trust region around qLogNEHVI plus the classifier; **not** MORBO).

## Matched-budget protocol (frozen)

Same number of true simulations for every method; shared Latin-hypercube start per seed; the same fixed penalty vector for invalid designs; test seeds 0-9 for everything reported, tuning seeds 100-104 only for tuning; budgets 50/100/200/500. Metric: hypervolume gap = 1 - HV / HV(reference front), normalised space, reference point 1.1, reference front = non-dominated union of every evaluated design on the task (pooled, so gaps are relative to what the study found). Statistics: exact paired Wilcoxon signed-rank, Holm correction within task and budget, d_z effect sizes, t 95% intervals. Wall-clock is logged separately as simulator time and method overhead. Details: `docs/PROTOCOL.md`.

## Headline results (all from `results/summary/FINAL_NUMBERS.md`)

**Regime map**: best method by mean HV gap (gap of the tuned GA and Holm p of best vs tuned GA in brackets; 10 seeds). The gripper row uses the stored noisy HV; with noise-free re-scoring (64 trials) no BoTorch comparison beats the tuned GA at any budget and SA-NSGA-II is better only at 50 simulations.

| task | 50 sims | 100 sims | 200 sims | 500 sims |
|---|---|---|---|---|
| easy | BoTorch q=1 0.115 (GA 0.199, Holm p=0.010) | BoTorch q=5 0.071 (GA 0.133, Holm p=0.010) | BoTorch q=5 0.051 (GA 0.100, Holm p=0.010) | BoTorch q=1 0.031 (GA 0.072, Holm p=0.010) |
| medium | SA-NSGA-II 0.240 (GA 0.272, Holm p=0.322) | BoTorch q=1 0.168 (GA 0.192, Holm p=0.148) | BoTorch q=1 0.118 (GA 0.124, Holm p=1.000) | BoTorch q=1 0.065 (GA 0.073, Holm p=0.480) |
| spatial | SA-NSGA-II 0.306 (GA 0.309, Holm p=0.967) | SA-NSGA-II 0.216 (GA 0.248, Holm p=0.129) | SA-NSGA-II 0.167 (GA 0.170, Holm p=0.557) | SA-NSGA-II 0.097 (GA 0.101, Holm p=0.695) |
| gripper (noisy HV) | BoTorch q=5 0.019 (GA 0.100, Holm p=0.010) | SA-NSGA-II 0.012 (GA 0.045, Holm p=0.012) | SA-NSGA-II 0.007 (GA 0.011, Holm p=0.336) | tuned GA 0.004 |

Counting the 16 task-by-budget cells against the tuned GA (Holm p < 0.05; gripper re-scored noise-free): SA-NSGA-II better / worse / tied = 5 / 0 / 11; BoTorch q=1 = 4 / 2 / 10.

**Crossover costs** (simulation cost above which a method reaches the tuned GA's 200-simulation quality in less wall-clock; overhead from isolated timing runs, simulations-needed from the 10-seed mean curves): BoTorch q=1 1.07 s (easy, needs 63 simulations), 113 s (medium, 95% bootstrap CI 45 s to never), never (spatial). SA-NSGA-II on the spatial task: 1.93 s (wide interval). Gripper crossover costs rest on the noisy HV and should be read with that caveat.

**Feasibility modelling (spatial, 200 simulations)**: HV gap of BoTorch q=1 0.230, with a feasibility model 0.123, tuned GA 0.170. The feasibility model beats the tuned GA in 8/10 seeds (Holm p = 0.027) and the headline BoTorch in 10/10 (Holm p = 0.004). The valid-only ablation (no classifier) reaches 0.155, not significantly worse than the variant (Holm p = 0.13), but 2 of 10 seeds stall on invalid proposals. Trust-region variant (n=5, exploratory): 0.097.

**C3, surrogate trust**: coverage reported in the C3 tables is marginal per objective. Raw 90% intervals of a deep ensemble cover only 0.598 ± 0.036 (easy, optimiser-chosen designs, n=10), split conformal restores 0.945 ± 0.017; joint coverage of all three objectives stays far below 0.90 (about 0.15-0.19 deep ensemble, 0.55-0.72 GP, 0.69-0.80 split conformal, 0.76-0.79 weighted conformal). Weighted conformal can return unbounded intervals (see `results/summary/review_checks.md`, section F3).

**C5, AI agents (exploratory)**: with the physics named in the prompt, round-1 designs of Gemini and Claude start above random designs on the easy task; with anonymised variables all three agents are near random. Feedback (round 2) helps only Gemini (+0.123 toy / +0.116 MuJoCo HV vs the round-1-plus-random control, 3/3 reps each); pooled over the 9 runs the effect is +0.037 / +0.035 and not distinguishable from zero. 3 runs per condition, uncontrolled chat sessions, not exactly replicable.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu   # pinned; CPU torch is enough
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# 20-simulation smoke run of the tuned GA, seed 0, easy task (CPU)
python scripts/run_benchmark.py --regime easy_mj --budget 20 --seed-list 0 --methods pymoo_tuned,random --workers 1 --out results/smoke
# BoTorch on CPU (slow without a GPU); use BENCH_BO_DEVICE=cuda for a GPU
BENCH_BO_DEVICE=cpu python scripts/run_benchmark.py --regime easy_mj --budget 24 --seed-list 0 --methods botorch_nehvi_q1 --workers 1 --out results/smoke
```

Regenerate figures from the shipped summaries: `make fig-regime-map fig-wallclock`. Reproduce everything that needs raw runs: unzip `release_assets/raw_runs.zip` at the repo root (creates `results/raw/`), then `make all`. `make help` lists targets. Tests: `pytest -q -m "not slow"`.

## Add your own method

A method is a function `fn(problem, budget, seed, **kw)` that spends exactly `budget` true simulations through `SimBudget` and returns `ev.result()`. Minimal example (`examples/hill_climber.py`, a mutation hill-climber on the non-dominated set):

```python
import numpy as np
from robot_arm_bench.evaluator import SimBudget, initial_design
from robot_arm_bench.hv import nondominated_mask
from methods.base import to_u, to_x

class HillClimber:
    def __init__(self, sigma=0.1): self.sigma = sigma
    def __call__(self, problem, budget, seed, n0=None, **kw):
        rng = np.random.default_rng(seed)
        ev = SimBudget(problem, budget)
        ev.evaluate(initial_design(problem, seed, n0)[:budget])          # shared start, counted
        while ev.remaining > 0:
            U = to_u(problem, np.array(ev.X)); nd = np.flatnonzero(nondominated_mask(problem.normalise(np.array(ev.F))))
            u = np.clip(U[rng.choice(nd)] + self.sigma * rng.standard_normal(problem.n_var), 0, 1)
            ev.evaluate(to_x(problem, u[None]))
        return ev.result()

METHODS = {"hill_climber": HillClimber()}
```

Benchmark it next to the baselines with the same seeds and budget:

```bash
python scripts/run_benchmark.py --regime easy_mj --budget 50 --seed-list 0,1,2 --methods random,pymoo_tuned,hill_climber --plugin examples/hill_climber.py --workers 3 --out results/mine
```

## Which script reproduces which figure

| figure / table | script | data it reads |
|---|---|---|
| `fig_regime_map` | `scripts/final_figures.py regime_map` | `results/summary/c1_gap_table.csv`, `c1_pairwise.csv`, `review/gripper_nf_*.csv` |
| `fig_wallclock` | `scripts/final_figures.py wallclock` | raw timing runs (`results/raw/timing*/runs`) |
| `fig_crossover` and `crossover_*.csv` | `scripts/c1_crossover.py` | raw main and timing runs |
| `fig_c3_final` | `scripts/final_figures.py c3` | `results/summary/c3/` tables |
| `fig_warmstart` | `scripts/final_figures.py warmstart` | `results/raw/llm_warmstart*` |
| `fig_designs`, `design_selected.json` | `scripts/design_fig.py` | raw main runs, `llm_study/` |
| `fig_why` | `scripts/why_fig.py` | raw main runs |
| `fig_feasibility`, `feas_*.csv` | `scripts/feas_report.py` | raw main and feas runs |
| `c1_gap_table.csv`, `c1_pairwise.csv` | `scripts/c1_analysis.py` | raw main runs |
| `FINAL_NUMBERS.md` | `scripts/final_numbers.py` | everything above |
| `review_checks.md`, `review/` | `scripts/review_*.py` | raw main and C3 runs |
| C3 tables | `scripts/c3_surrogate_study.py`, `c3_report.py` | raw main runs |
| C5 scoring and figures | `scripts/llm_chat_*.py`, `llm_warmstart*.py` | `llm_study/` |

## Hardware and wall-clock caveats

Results were produced on a 24-thread CPU machine with 62 GB RAM and one NVIDIA RTX 3090 Ti (BoTorch ran on the GPU, up to 5 concurrent jobs per batch). Method overhead depends strongly on hardware and on other load: BoTorch overhead in the main runs was measured with several concurrent jobs and, on some days, an unrelated job on the same machine, so only the isolated single-run timings (`results/raw/timing*`, one run per cell, n=1) are used for the crossover analysis. Simulator cost per evaluation is similar across methods; overhead is what differs.

## Limitations

- Quasi-static sizing: torque is the rigid-body demand along a scripted min-jerk tour, not closed-loop control; tip sag comes from an analytic Euler-Bernoulli beam model (a rigid-body simulator does not bend links).
- The reference front for HV gaps is pooled from the study's own runs, so gaps are relative; raw HV is reported alongside and gives the same rankings.
- Tuning effort is unequal: the GA was tuned over 48 configurations on 5 tuning seeds, BoTorch only had its acquisition function chosen on toy tasks.
- The gripper objective is noisy; headline HV uses the stored 8-trial scores (winner's curse), see the noise-free re-scoring in `results/summary/review_checks.md`.
- The AI-agent study is exploratory: chat apps, 3 runs per condition, hidden tools and system prompts possible, no seeds.
- Seed-0 timing runs are single runs; no run-to-run confidence intervals for wall-clock.

## Citation and licence

Cite via `CITATION.cff`. Code: MIT (`LICENSE`). Results data and figures (`results/`, `llm_study/scores`, `docs/`): CC-BY-4.0.
