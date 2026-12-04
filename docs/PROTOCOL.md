# Frozen protocol

Source of truth: `robot_arm_bench/protocol.py` and `configs/protocol.json`. Changes after results exist are only allowed with a dated entry in `DEVIATIONS.md`.

- **Normalisation**: per task, ideal and nadir from 3000 random valid designs (seed 999), frozen 2026-11-20 (`configs/frozen/`). Ideal = (0, 0.9 x min torque, 0.9 x min sag); nadir = (1, 90th percentile torque, 90th percentile sag).
- **Reference points**: HV at 1.0, 1.1 (primary) and 1.5 in normalised space.
- **Budgets**: true simulations 50, 100, 200, 500 (headline runs: 200 for all methods; 500 where stated).
- **Seeds**: test seeds 0-9 for every reported number; tuning seeds 100-104 only for tuning the GA and checking acquisition choices.
- **Initial design**: Latin hypercube, shared by every method for a given seed, `n0 = max(20, 2 n_var + 1)` (45 for the 22-variable spatial task), seeded by `(seed, 777)`; initial designs count against the budget.
- **Invalid designs**: fixed penalty objectives (planar tasks `[1, 400, 400]`, spatial `[1, 400, 400]`) that every method sees as ordinary objectives; they still cost a simulation. Torque limit 60 N·m.
- **Primary metric**: HV gap = 1 - HV(run) / HV(reference front); reference front = non-dominated set of the union of every evaluated design of every method, seed and budget on the task, rebuilt once at the end (2026-11-29). Secondary: IGD+. Raw HV is reported too.
- **Statistics**: exact two-sided paired Wilcoxon signed-rank over seeds, Holm correction within task x budget (x reference), d_z paired effect size, t 95% CI. With n=10 the smallest attainable p is 0.002, with n=5 it is 0.0625.
- **Timing**: `OMP_NUM_THREADS=1`; simulator time and method overhead logged separately; crossover analysis uses isolated single-run timings.
- **Libraries**: final numbers use BoTorch (BO) and pymoo (GA); the numpy implementations are cross-checks (`tests/test_methods.py`).
