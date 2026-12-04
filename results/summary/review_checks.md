# Review checks (final week, 2026-12-02)
All numbers re-derived from the saved raw runs (CPU, read-only; no optimisation run, no change to `robot_arm_bench/` for these checks). Scripts: `scripts/review_metrics.py`, `review_gripper_noise.py`, `review_c3_joint.py`, `review_checks_md.py`. Tables in `results/summary/review/`.

## 1. How each method handles invalid designs

**Where invalid designs come from.** Only the `spatial` evaluator has a material share (7.2% of random designs, frozen `MJ_BOUNDS`); `medium_mj` 0.27%; `easy_mj` and `gripper` 0%. The evaluator returns a FIXED penalty vector in raw units (reasons: compile_error, rest_collision, non_finite_dynamics, actuator_limit):

`robot_arm_bench/mujoco/spatial.py:238-258`
```python
        d = p.decode(x)
        try:
            m, dd = self.model(d)
        except Exception as e:
            return dict(F=PENALTY3.copy(), valid=False, reason=f"compile_error:{type(e).__name__}")
        dd.qpos[:] = self.q_home(m)
        if self.contacts(m, dd) > 0:
            return dict(F=PENALTY3.copy(), valid=False, reason="rest_collision")
        sols, warm = [], self.q_home(m)
        for tgt in p.targets:
            q = self.ik(m, dd, tgt, warm)
            if q is not None:
                sols.append(q); warm = q
        miss = 1.0 - len(sols) / len(p.targets)
        peak = self.tour(m, dd, np.array(sols)) if sols else self.static_peak(m, dd)
        if not np.isfinite(peak).all():
            return dict(F=PENALTY3.copy(), valid=False, reason="non_finite_dynamics")
        s = d["s"]                                  # joint order: yaw, pitch 1..n, wrist -> matches nv ordering
        if np.any(peak > RATED_TORQUE * s):
            return dict(F=PENALTY3.copy(), valid=False, reason="actuator_limit")
        _, sag = p.statics3(d)
```
In normalised space the penalty (1, 400, 400) is (1, 7.89, 29.39) for spatial (13.3/19.8 for medium_mj), i.e. far outside the HV reference box (1.1), so an invalid design contributes zero hypervolume and never enters a Pareto front.

**No method has a constraint handler.** `SimBudget.evaluate` (shared by every method) simply calls `problem.evaluate`, stores the penalty vector as the objective vector of the design, counts it as one true simulation, and returns it:

`robot_arm_bench/evaluator.py:77-98`
```python
    def evaluate(self, X):
        out = []
        for x in np.atleast_2d(X):
            x = self.p.canonical(x)
            k = x.tobytes()
            if k in self._cache:
                self.n_dup += 1
                out.append(self._cache[k])
                continue
            if self.n_sims >= self.budget:
                raise BudgetExhausted
            t_a = time.perf_counter()
            f = np.asarray(self.p.evaluate(x[None])[0])
            t_b = time.perf_counter()
            self.t_sim.append(t_b - t_a); self.t_elapsed.append(t_b - self._t0)
            self._cache[k] = f
            self.X.append(x)
            self.F.append(f)
            out.append(f)
            self._log()
            self._checkpoint()
        return np.array(out)
```
Per method (all of them see the penalty vector as an ordinary objective value; none uses the `valid` flag, a constraint-violation column, or pymoo's constraint domination):

| method | what it does with an invalid design |
|---|---|
| random | nothing: draws uniform designs, penalty value is stored and ignored (`random_search`) |
| tuned GA (pymoo NSGA-II, `pymoo_nsga2`) | penalty vector is passed to pymoo as the objective value `F` (no `G`/`CV` constraint, so no constraint domination): `infills.set("F", ev.evaluate(X))`. The penalty point is dominated by (almost) every valid design, so it loses in rank/crowding survival and is discarded by selection |
| SA-NSGA-II (`sa_nsga2`, numpy) | penalty vectors stay in the training data of the three independent GPs: `sur.fit(U, F)` with raw F; no filtering, no log transform in the headline runs. The GPs therefore see targets of 400 next to ~5-50 |
| GP-BO (`parego`, numpy) | penalty vectors enter the augmented-Tchebycheff scalarisation after min-max normalisation of the observed F: `Fn = _normalise_obs(Fm)` with `lo, hi = F.min(0), F.max(0)`, so ONE invalid design sets hi = 400 for torque and sag and compresses the scale of all valid designs |
| BoTorch qLogNEHVI | penalty vectors are normalised with the frozen bounds and fitted by the objective GPs like any other observation: `Y = -problem.normalise(np.array(ev.F))`; the reference point 1.1 keeps them out of the hypervolume, but they distort the GP fits |
| feasibility variant / ablation (extra, 2026-11-30) | objective GPs on valid designs only (`valid_mask`), optional separate validity GP as an outcome constraint (`methods/feas.py`) |

`methods/base.py:205-207`
```python
def _normalise_obs(F):
    lo, hi = F.min(0), F.max(0)
    return (F - lo) / np.where(hi - lo > 1e-12, hi - lo, 1.0)
```
`methods/base.py:225-227`
```python
        Fn = _normalise_obs(Fm)
        y = np.max(lam * Fn, 1) + rho * (lam * Fn).sum(1)
        gp.fit(U, y)
```
`methods/base.py:262-262`
```python
        sur.fit(U, F)
```
`methods/lib.py:205-205`
```python
        Y = -problem.normalise(np.array(ev.F))                  # maximise
```
`methods/lib.py:394-394`
```python
        infills.set("F", ev.evaluate(X))
```
## 2. Tuning effort (tuning seeds 100-104 only)

| method | tuned on seeds 100-104 | configurations tried | left at defaults |
|---|---|---|---|
| tuned GA (pymoo NSGA-II) | pop {10,20,40} x eta_c {5,20} x eta_m {5,20} x pm_mult {1,3} x bound_mode {bounded, clip} (`scripts/tune_ga.py --impl pymoo`) | 48 configurations x 5 tuning seeds x 200 sims = 240 runs = 48,000 sims per regime (4 MuJoCo regimes; `results/raw/main/<regime>_pymoo_ga_tuning.csv`, 240 rows each). Chosen: easy_mj pop 10 / eta 5,5 / pm x3 / clip; medium_mj pop 20 / 5,5 / x1 / clip; spatial pop 20 / eta_c 5, eta_m 20 / x1 / clip; gripper pop 10 / 5,5 / x1 / clip | crossover prob 0.9, SBX prob_var 0.5, PM prob 0.9, duplicate elimination on, binary tournament on dominance+crowding, first population = shared LHS design |
| BoTorch qLogNEHVI q=1 / q=5 | only the ACQUISITION FUNCTION was selected on tuning seeds: qLogEHVI vs qLogNEHVI, q in {1,5}, run on the two TOY regimes (easy, medium), 2 acquisitions x 2 q x 2 regimes x 5 seeds = 40 runs (`results/summary/v2/tuning_acq_compare.csv`; NEHVI won all four cells, rule fixed beforehand). No tuning on the MuJoCo regimes | 2 acquisitions (x q) | GP: BoTorch `SingleTaskGP` default (Matern-5/2 ARD kernel, default lengthscale/noise priors, outcome standardisation), one GP per objective in a `ModelListGP`, fit by `fit_gpytorch_mll` (L-BFGS); acquisition: 10 restarts, 512 raw samples, 128 MC samples, batch_limit 5, maxiter 200 (BoTorch tutorial values); reference point 1.1 (protocol); cold GP fits every iteration in the headline runs |
| GP-BO (ParEGO, numpy/sklearn) | nothing | 0 | sklearn GP: ConstantKernel * Matern-5/2 ARD (lengthscale init 0.3, bounds 1e-2..1e1) + WhiteKernel(1e-4), hyper-parameters re-optimised every 5 fits (1 restart); ParEGO: rho 0.05, random Dirichlet weight each step, 3000 random + 1000 local candidates, EI |
| SA-NSGA-II (numpy) | nothing | 0 | same sklearn GP per objective (refit every 3 fits); inner NSGA-II pop 60, 40 generations; batch 5 per round, greedy max-min spread selection; SBX eta_c 15, PM eta_m 20 |
| random | nothing | 0 | uniform draws after the shared LHS design |

Caveats: (i) the tuned GA gets 48,000 tuning sims per regime, the BO/SA methods none (on MuJoCo), so the GA is the only baseline with a tuned configuration; GP kernels and the SA-NSGA-II settings were never tuned. (ii) The EHVI/NEHVI choice was made on toy regimes, not on MuJoCo. (iii) The headline BoTorch settings are library defaults; the feasibility variant (extra) used the same settings.

## 3. Raw HV vs HV gap (reference point 1.1, mean ± 95% t-CI over 10 seeds; gap = 1 - HV/HV_ref with the union reference front)

Because the gap is 1 - HV/HV_ref with ONE constant HV_ref per task (easy_mj 1.0596, medium_mj 0.9535, spatial 0.9788, gripper 1.1758), the mean ranking by raw HV and by gap are identical by construction (checked numerically: **0 of 16 cells differ**). Cells where the ranking by raw HV at reference point 1.1 differs from the ranking at another reference point or from IGD+ are flagged in the last columns (differences in the rank order of any pair of methods, ties in the mean not considered).

### easy_mj

| method | HV@50 (gap) | HV@100 (gap) | HV@200 (gap) | HV@500 (gap) |
|---|---|---|---|---|
| BoTorch q=1 | 0.938 ± 0.007 (0.115) | 0.977 ± 0.006 (0.078) | 1.005 ± 0.004 (0.052) | 1.026 ± 0.003 (0.031) |
| BoTorch q=5 | 0.935 ± 0.008 (0.118) | 0.985 ± 0.004 (0.071) | 1.006 ± 0.005 (0.051) | 1.025 ± 0.002 (0.032) |
| GP-BO (ParEGO) | 0.862 ± 0.021 (0.187) | 0.922 ± 0.011 (0.130) | 0.959 ± 0.006 (0.095) | 0.997 ± 0.005 (0.060) |
| SA-NSGA-II | 0.901 ± 0.008 (0.149) | 0.951 ± 0.008 (0.102) | 0.989 ± 0.005 (0.066) | 1.015 ± 0.002 (0.043) |
| tuned GA | 0.849 ± 0.019 (0.199) | 0.919 ± 0.008 (0.133) | 0.954 ± 0.009 (0.100) | 0.983 ± 0.004 (0.072) |
| random | 0.763 ± 0.025 (0.279) | 0.831 ± 0.020 (0.216) | 0.862 ± 0.016 (0.187) | 0.917 ± 0.016 (0.135) |

### medium_mj

| method | HV@50 (gap) | HV@100 (gap) | HV@200 (gap) | HV@500 (gap) |
|---|---|---|---|---|
| BoTorch q=1 | 0.722 ± 0.033 (0.243) | 0.793 ± 0.027 (0.168) | 0.841 ± 0.016 (0.118) | 0.891 ± 0.009 (0.065) |
| BoTorch q=5 | 0.699 ± 0.032 (0.267) | 0.785 ± 0.030 (0.177) | 0.836 ± 0.021 (0.123) | 0.888 ± 0.008 (0.068) |
| GP-BO (ParEGO) | 0.694 ± 0.025 (0.272) | 0.772 ± 0.023 (0.190) | 0.817 ± 0.020 (0.144) | 0.854 ± 0.016 (0.105) |
| SA-NSGA-II | 0.725 ± 0.033 (0.240) | 0.792 ± 0.027 (0.169) | 0.839 ± 0.019 (0.120) | 0.891 ± 0.015 (0.066) |
| tuned GA | 0.694 ± 0.032 (0.272) | 0.771 ± 0.020 (0.192) | 0.835 ± 0.015 (0.124) | 0.884 ± 0.006 (0.073) |
| random | 0.689 ± 0.022 (0.277) | 0.728 ± 0.023 (0.236) | 0.774 ± 0.013 (0.188) | 0.820 ± 0.016 (0.140) |

### spatial

| method | HV@50 (gap) | HV@100 (gap) | HV@200 (gap) | HV@500 (gap) |
|---|---|---|---|---|
| BoTorch q=1 | 0.673 ± 0.015 (0.312) | 0.716 ± 0.022 (0.268) | 0.754 ± 0.017 (0.230) | 0.798 ± 0.017 (0.185) |
| BoTorch q=5 | 0.670 ± 0.011 (0.315) | 0.698 ± 0.013 (0.287) | 0.734 ± 0.017 (0.250) | 0.788 ± 0.022 (0.195) |
| GP-BO (ParEGO) | 0.670 ± 0.013 (0.315) | 0.693 ± 0.018 (0.292) | 0.712 ± 0.016 (0.273) | 0.738 ± 0.013 (0.246) |
| SA-NSGA-II | 0.679 ± 0.022 (0.306) | 0.768 ± 0.035 (0.216) | 0.815 ± 0.033 (0.167) | 0.884 ± 0.020 (0.097) |
| tuned GA | 0.676 ± 0.011 (0.309) | 0.736 ± 0.009 (0.248) | 0.813 ± 0.014 (0.170) | 0.880 ± 0.015 (0.101) |
| random | 0.666 ± 0.016 (0.320) | 0.706 ± 0.009 (0.279) | 0.741 ± 0.009 (0.243) | 0.778 ± 0.010 (0.205) |

### gripper

| method | HV@50 (gap) | HV@100 (gap) | HV@200 (gap) | HV@500 (gap) |
|---|---|---|---|---|
| BoTorch q=1 | 1.148 ± 0.010 (0.024) | 1.157 ± 0.006 (0.016) | 1.163 ± 0.004 (0.011) | 1.166 ± 0.003 (0.008) |
| BoTorch q=5 | 1.154 ± 0.004 (0.019) | 1.158 ± 0.004 (0.015) | 1.163 ± 0.004 (0.011) | 1.165 ± 0.002 (0.009) |
| GP-BO (ParEGO) | 1.117 ± 0.023 (0.050) | 1.141 ± 0.005 (0.029) | 1.160 ± 0.004 (0.013) | 1.169 ± 0.001 (0.006) |
| SA-NSGA-II | 1.147 ± 0.017 (0.025) | 1.162 ± 0.005 (0.012) | 1.167 ± 0.004 (0.007) | 1.169 ± 0.003 (0.006) |
| tuned GA | 1.058 ± 0.037 (0.100) | 1.123 ± 0.023 (0.045) | 1.163 ± 0.005 (0.011) | 1.171 ± 0.002 (0.004) |
| random | 0.945 ± 0.039 (0.197) | 1.003 ± 0.020 (0.147) | 1.038 ± 0.007 (0.117) | 1.072 ± 0.010 (0.088) |

Ranking flags (True = the ranking of the 6 methods by mean differs from the ranking by raw HV@1.1):

| regime | budget | raw HV vs gap | HV@1.0 | HV@1.2 | HV@1.5 | IGD+ |
|---|---|---|---|---|---|---|
| easy_mj | 50 | no | no | no | no | no |
| easy_mj | 100 | no | no | no | **yes** | no |
| easy_mj | 200 | no | no | no | no | **yes** |
| easy_mj | 500 | no | no | no | no | no |
| gripper | 50 | no | no | no | **yes** | no |
| gripper | 100 | no | no | no | no | **yes** |
| gripper | 200 | no | no | no | no | **yes** |
| gripper | 500 | no | no | no | no | no |
| medium_mj | 50 | no | **yes** | no | no | **yes** |
| medium_mj | 100 | no | no | **yes** | **yes** | **yes** |
| medium_mj | 200 | no | no | no | **yes** | **yes** |
| medium_mj | 500 | no | no | **yes** | **yes** | **yes** |
| spatial | 50 | no | **yes** | no | **yes** | **yes** |
| spatial | 100 | no | no | no | **yes** | no |
| spatial | 200 | no | **yes** | no | **yes** | **yes** |
| spatial | 500 | no | no | no | no | no |

Cells flagged: raw HV vs gap 0/16; HV@1.0 3/16; HV@1.2 2/16; HV@1.5 8/16; IGD+ 9/16. The gripper has a union reference front of only 3 designs (HV_ref 1.1758; noisy F), so gripper IGD+ is a weak metric.

## 4. Metric robustness of the 16 C1 cells (4 tasks x budgets 50/100/200/500)

Winner = method with the lowest mean metric in the cell; Holm pattern = Wilcoxon (exact, two-sided) of each of the 5 other methods vs the tuned GA on paired seeds, Holm over those 5 within the cell, verdict better/worse/ns at 0.05. Baseline = HV gap at ref 1.1 (re-derived here; matches `c1_gap_table.csv` to 1e-16 and `c1_pairwise.csv` Holm p exactly). IGD+ = Ishibuchi 2015 to the same union front (lower is better). HV@1.2: gap to the HV of the same union front at reference point 1.2.

### IGD+: winner changed in 4/16 cells, full ranking changed in 9/16, Holm verdict changed in 4/16

| regime | budget | winner (gap@1.1) | winner (IGD+) | Holm vs GA changes (gap@1.1 -> IGD+) | ranking changed |
|---|---|---|---|---|---|
| easy_mj | 50 | BoTorch q=1 | BoTorch q=1 | - | no |
| easy_mj | 100 | BoTorch q=5 | BoTorch q=5 | gp_bo: ns->better | no |
| easy_mj | 200 | BoTorch q=5 | BoTorch q=1 **(changed)** | - | yes |
| easy_mj | 500 | BoTorch q=1 | BoTorch q=1 | - | no |
| gripper | 50 | BoTorch q=5 | BoTorch q=5 | - | no |
| gripper | 100 | SA-NSGA-II | BoTorch q=5 **(changed)** | gp_bo: ns->better; sa_nsga2: better->ns | yes |
| gripper | 200 | SA-NSGA-II | SA-NSGA-II | - | yes |
| gripper | 500 | tuned GA | tuned GA | botorch_nehvi_q5: worse->ns; gp_bo: worse->ns | no |
| medium_mj | 50 | SA-NSGA-II | SA-NSGA-II | - | yes |
| medium_mj | 100 | BoTorch q=1 | BoTorch q=1 | random: worse->ns | yes |
| medium_mj | 200 | BoTorch q=1 | BoTorch q=1 | - | yes |
| medium_mj | 500 | BoTorch q=1 | BoTorch q=1 | - | yes |
| spatial | 50 | SA-NSGA-II | tuned GA **(changed)** | - | yes |
| spatial | 100 | SA-NSGA-II | SA-NSGA-II | - | no |
| spatial | 200 | SA-NSGA-II | tuned GA **(changed)** | - | yes |
| spatial | 500 | SA-NSGA-II | SA-NSGA-II | - | no |

### gap at ref 1.2: winner changed in 2/16 cells, full ranking changed in 2/16, Holm verdict changed in 0/16

| regime | budget | winner (gap@1.1) | winner (gap at ref 1.2) | Holm vs GA changes (gap@1.1 -> gap at ref 1.2) | ranking changed |
|---|---|---|---|---|---|
| easy_mj | 50 | BoTorch q=1 | BoTorch q=1 | - | no |
| easy_mj | 100 | BoTorch q=5 | BoTorch q=5 | - | no |
| easy_mj | 200 | BoTorch q=5 | BoTorch q=5 | - | no |
| easy_mj | 500 | BoTorch q=1 | BoTorch q=1 | - | no |
| gripper | 50 | BoTorch q=5 | BoTorch q=5 | - | no |
| gripper | 100 | SA-NSGA-II | SA-NSGA-II | - | no |
| gripper | 200 | SA-NSGA-II | SA-NSGA-II | - | no |
| gripper | 500 | tuned GA | tuned GA | - | no |
| medium_mj | 50 | SA-NSGA-II | SA-NSGA-II | - | no |
| medium_mj | 100 | BoTorch q=1 | SA-NSGA-II **(changed)** | - | yes |
| medium_mj | 200 | BoTorch q=1 | BoTorch q=1 | - | no |
| medium_mj | 500 | BoTorch q=1 | SA-NSGA-II **(changed)** | - | yes |
| spatial | 50 | SA-NSGA-II | SA-NSGA-II | - | no |
| spatial | 100 | SA-NSGA-II | SA-NSGA-II | - | no |
| spatial | 200 | SA-NSGA-II | SA-NSGA-II | - | no |
| spatial | 500 | SA-NSGA-II | SA-NSGA-II | - | no |

Winners under the baseline: easy_mj@50: BoTorch q=1; easy_mj@100: BoTorch q=5; easy_mj@200: BoTorch q=5; easy_mj@500: BoTorch q=1; gripper@50: BoTorch q=5; gripper@100: SA-NSGA-II; gripper@200: SA-NSGA-II; gripper@500: tuned GA; medium_mj@50: SA-NSGA-II; medium_mj@100: BoTorch q=1; medium_mj@200: BoTorch q=1; medium_mj@500: BoTorch q=1; spatial@50: SA-NSGA-II; spatial@100: SA-NSGA-II; spatial@200: SA-NSGA-II; spatial@500: SA-NSGA-II

## 5. Initial designs before the first model-based proposal

`n0 = max(20, 2*n_var + 1)` (`robot_arm_bench/evaluator.py:default_n0`), the same Latin-hypercube design for every method of a (task, seed). Verified on the saved runs: for all methods and seeds the first n0 designs equal `initial_design(problem, seed)` exactly.

| task | n_var | n0 (LHS designs) | what happens first for each method |
|---|---|---|---|
| easy_mj | 5 | 20 | BoTorch q=1: first model-based proposal is sim 21; q=5: sims 21-25 (greedy batch); GP-BO (ParEGO): sim 21; SA-NSGA-II: sims 21-25 (first batch of 5); tuned GA (pop 10): the 20 LHS designs are the first population (truncated to 10 by survival), first offspring = sim 21; random: first non-LHS draw = sim 21 (no model at all) |
| medium_mj | 12 | 25 | same, first model-based sim = 26 (GA pop 20) |
| spatial | 22 | 45 | same, first model-based sim = 46 (GA pop 20) |
| gripper | 5 | 20 | same, first model-based sim = 21 (GA pop 10) |

At 50 sims on spatial a BO method has had only 5 model-based proposals; at 200 sims 22.5% of the budget is LHS (10% at 500). For GA the LHS is the starting population, not a separate phase.

**BoTorch's first 40 sims on the analytic easy task (toy `easy`, 5 variables, n0 = 20; results/summary/v2 runs, seeds 0-9):** exactly **20 of 40** are initial LHS designs (min = max over the 10 seeds, for qLogNEHVI q=1/q=5 and qLogEHVI), the other 20 are BoTorch proposals. MuJoCo easy_mj (same n0 = 20): 20 of 40 for BoTorch q=1 and q=5 (all seeds). For comparison spatial (n0 = 45): 40 of the first 40 sims are initial designs, i.e. BoTorch has made no proposal yet at 40.

## 6. Gripper noise: noisy (k=8) or re-evaluated HV?

**The headline HV / gaps for the gripper are computed on the stored NOISY k=8 evaluations** (`GraspProblem.k_trials = 8`; every simulation draws a new noise stream, fail_rate = share of 8 failed trials; `scripts/run_benchmark.py` computes HV on `res["F"]` as stored; the re-evaluation in `reevaluation_gap` is a surrogate check, not a re-measurement of the final set). With 8 trials the fail rate is quantised in steps of 0.125, and selecting non-dominated designs from noisy values favours lucky draws (winner's curse).

Re-evaluation (CPU, no optimisation): each run's final non-dominated set at 500 sims (non-dominated by the stored noisy F), 10 seeds x 6 methods = 471 designs, re-evaluated with k=64 trials (same 64 noise streams for all designs; mass and footprint are deterministic). HV at ref 1.1, frozen gripper bounds. `scripts/review_gripper_noise.py`.

| method | n designs per run | HV@500 noisy k=8 (headline) | rank | HV of re-evaluated set k=64 | rank | mean fail rate of the set: k=8 -> k=64 |
|---|---|---|---|---|---|---|
| random | 15.3 | 1.0724 ± 0.0098 | 6 | 1.0539 ± 0.0235 | 1 | 0.222 -> 0.264 |
| BoTorch q=5 | 4.3 | 1.1652 ± 0.0020 | 5 | 1.0414 ± 0.0350 | 2 | 0.292 -> 0.426 |
| BoTorch q=1 | 4.6 | 1.1662 ± 0.0031 | 4 | 0.9816 ± 0.0779 | 3 | 0.278 -> 0.421 |
| SA-NSGA-II | 9.1 | 1.1693 ± 0.0030 | 2 | 0.9794 ± 0.0975 | 4 | 0.298 -> 0.482 |
| tuned GA | 8.0 | 1.1707 ± 0.0018 | 1 | 0.9541 ± 0.0640 | 5 | 0.227 -> 0.509 |
| GP-BO (ParEGO) | 5.8 | 1.1685 ± 0.0014 | 3 | 0.9424 ± 0.0713 | 6 | 0.277 -> 0.472 |

**The ranking changes.** Noisy HV: tuned GA > SA-NSGA-II > GP-BO > BoTorch q=1 > BoTorch q=5 >> random (differences among the first five are 0.0014-0.0056 HV, i.e. within about one CI half-width except vs random). Re-evaluated at k=64: random (1.054) > BoTorch q=5 (1.041) > BoTorch q=1 > SA-NSGA-II > tuned GA (0.954) > GP-BO (0.942); the CIs are wide (±0.02-0.10) and only random vs tuned GA (paired diff +0.100, Wilcoxon p=0.010) and BoTorch q=5 vs tuned GA (diff +0.087, p=0.049, uncorrected) are nominally below 0.05; with 5 uncorrected comparisons only the random result survives Holm (p x 5 = 0.049). In the headline noisy metric all non-random methods tie within ~0.006 and random is clearly last; after re-evaluation the noisy-metric winner (tuned GA) falls to rank 5 and random, which has by far the largest non-dominated sets (15.3 designs vs 4-9), rises to rank 1. Part of the random advantage is set size (more designs, more chances for the HV); part is that every method's noisy fail rates are optimistic (the sets' mean fail rate rises from 0.22-0.30 to 0.26-0.51 at k=64, most for the exploiting methods: tuned GA 0.23 -> 0.51, SA-NSGA-II 0.30 -> 0.48, GP-BO 0.28 -> 0.47, BoTorch 0.28-0.29 -> 0.42-0.43, random 0.22 -> 0.26).

Consequence for the report: the gripper rows of the C1 map (noisy k=8 HV) should not be read as a ranking of true designs; they rank methods by noisy-HV, and the noise-free-ish ranking is different. This is a measurement of the evaluation noise, not of a method defect, and the headline numbers are unchanged.

## 7. C3 coverage: marginal or joint?

**Reported coverage in `results/summary/c3` and FINAL_NUMBERS.md is MARGINAL per objective** (`cov90`, `cov90_split_cp`, `cov90_weighted_cp`: one number per objective, share of designs whose true objective j lies in the 90% interval for objective j). Joint coverage (all three true objectives inside their intervals at the same design) was not computed. It is computed here (`scripts/review_c3_joint.py`), refitting the identical surrogates, calibration sets, shift model and weights (marginal numbers reproduce the saved units to 2e-16), on the optimiser-chosen designs (sims n0..499 of each optimiser's own run, 'all' split), mean over 10 seeds and over the 5 optimisers (per-optimiser values are in `c3_joint_coverage.csv`). Nominal level 0.90 per objective; if the three objectives were independent the joint level would be 0.9^3 = 0.729.

| task | n_train | model | interval | joint coverage | marginal mean | marg. reach_miss / torque / sag |
|---|---|---|---|---|---|---|
| easy_mj | 100 | DeepEnsemble | GP / ensemble Gaussian 90% | **0.149** | 0.536 | 0.396 / 0.541 / 0.670 |
| easy_mj | 100 | DeepEnsemble | split conformal | **0.801** | 0.928 | 0.932 / 0.938 / 0.915 |
| easy_mj | 100 | DeepEnsemble | weighted conformal | **0.781** | 0.920 | 0.939 / 0.923 / 0.897 |
| easy_mj | 100 | GP | GP / ensemble Gaussian 90% | **0.681** | 0.880 | 0.844 / 0.900 / 0.897 |
| easy_mj | 100 | GP | split conformal | **0.735** | 0.903 | 0.899 / 0.950 / 0.861 |
| easy_mj | 100 | GP | weighted conformal | **0.776** | 0.919 | 0.938 / 0.921 / 0.899 |
| easy_mj | 200 | DeepEnsemble | GP / ensemble Gaussian 90% | **0.176** | 0.565 | 0.417 / 0.554 / 0.725 |
| easy_mj | 200 | DeepEnsemble | split conformal | **0.792** | 0.925 | 0.928 / 0.941 / 0.906 |
| easy_mj | 200 | DeepEnsemble | weighted conformal | **0.792** | 0.925 | 0.936 / 0.936 / 0.901 |
| easy_mj | 200 | GP | GP / ensemble Gaussian 90% | **0.718** | 0.895 | 0.888 / 0.897 / 0.902 |
| easy_mj | 200 | GP | split conformal | **0.742** | 0.907 | 0.914 / 0.950 / 0.856 |
| easy_mj | 200 | GP | weighted conformal | **0.780** | 0.921 | 0.941 / 0.923 / 0.900 |
| medium_mj | 100 | DeepEnsemble | GP / ensemble Gaussian 90% | **0.179** | 0.538 | 0.420 / 0.579 / 0.615 |
| medium_mj | 100 | DeepEnsemble | split conformal | **0.721** | 0.892 | 0.879 / 0.926 / 0.871 |
| medium_mj | 100 | DeepEnsemble | weighted conformal | **0.781** | 0.916 | 0.922 / 0.937 / 0.891 |
| medium_mj | 100 | GP | GP / ensemble Gaussian 90% | **0.553** | 0.815 | 0.802 / 0.843 / 0.800 |
| medium_mj | 100 | GP | split conformal | **0.711** | 0.890 | 0.855 / 0.928 / 0.887 |
| medium_mj | 100 | GP | weighted conformal | **0.788** | 0.920 | 0.913 / 0.941 / 0.905 |
| medium_mj | 200 | DeepEnsemble | GP / ensemble Gaussian 90% | **0.186** | 0.554 | 0.437 / 0.555 / 0.669 |
| medium_mj | 200 | DeepEnsemble | split conformal | **0.720** | 0.892 | 0.887 / 0.929 / 0.859 |
| medium_mj | 200 | DeepEnsemble | weighted conformal | **0.770** | 0.911 | 0.915 / 0.942 / 0.877 |
| medium_mj | 200 | GP | GP / ensemble Gaussian 90% | **0.606** | 0.838 | 0.820 / 0.866 / 0.829 |
| medium_mj | 200 | GP | split conformal | **0.692** | 0.880 | 0.845 / 0.912 / 0.884 |
| medium_mj | 200 | GP | weighted conformal | **0.758** | 0.906 | 0.895 / 0.930 / 0.894 |

Reading: marginal 90% intervals give joint coverage of ~0.55-0.72 (GP Gaussian), ~0.15-0.19 (deep-ensemble Gaussian, strongly overconfident), 0.69-0.80 (split conformal) and 0.76-0.79 (weighted conformal); no method reaches 0.90 jointly. Joint coverage is within about 0.01 of the product of the three marginal coverages in every task/model/interval cell (e.g. easy_mj GP split conformal 0.739 vs product 0.740; medium_mj GP Gaussian 0.579 vs 0.566), so the errors of the three objectives look close to independent and a 3-objective design is covered at roughly 0.9^3 = 0.73 at best when each marginal is at 0.90. Caveat on weighted conformal: where the weighted quantile is infinite (test weight dominates), the interval is infinite and counts as covered: this affects 5.3% of all weighted-conformal test points (0.2% in easy_mj, 10.4% in medium_mj), so its coverage there is partly vacuous.

## 8. LLM chat sessions (`llm_study/replies/log.csv`)

27 rows (round-1 sessions: 3 models x 3 prompts x 3 reps); every row has all 8 fields filled, but several fields are weak:

| model | version shown in app | thinking mode | date | prompts (reps) | used_tools |
|---|---|---|---|---|---|
| claude | Claude Opus | high | 2026-11-18 | easy_named x3, easy_obfuscated x3, medium_named x3 | no: 9 |
| gemini | Gemini Hydrogen | as shown in app | 2026-11-18 | easy_named x3, easy_obfuscated x3, medium_named x3 | unclear: 6, no: 3 |
| gpt | GPT-6 Astra | high | 2026-11-18 | easy_named x3, easy_obfuscated x3, medium_named x3 | no: 8, unclear: 1 |

Flags:
- All 27 logged sessions are from one day (2026-11-18); no time of day, no session/chat id, no record that each rep was a fresh chat.
- Round-2 (feedback) sessions are NOT in the log: 27 `*_round2.md` replies and 27 `*_feedback.md` files exist in `llm_study/replies/`, with no date, model version, thinking mode or tool flag recorded for them (DEVIATIONS.md mentions round 2 but not the session metadata).
- Gemini: thinking mode is recorded as "as shown in app" (i.e. not recorded); version string "Gemini Hydrogen" has no build number.
- Claude: "Claude Opus" has no version number; GPT: "GPT-6 Astra" but the ChatGPT surface (Chat or Work) is not recorded (noted in the notes column).
- `used_tools` is "unclear" for 7/27 sessions (GPT easy_named rep1; Gemini easy_named reps 1-3 and medium_named reps 1-3); 20 are 'no' based on a regex/manual scan of the reply text, not on the app's tool log.
- No temperature / memory / custom-instruction / web-search settings are logged; no `medium_obfuscated` prompt exists (3 prompts only: easy_named, easy_obfuscated, medium_named).

# Follow-up checks (CPU only, nice -n 19; GPU queue untouched)

## F1. Gripper, noise-free scoring (k=64 re-evaluation at every budget)

Method (`scripts/review_gripper_noisefree.py`): for every method, seed 0-9 and budget 50/100/200/500 the run's non-dominated set at that budget (non-dominated by the stored noisy k=8 values of the first `budget` sims) was re-evaluated with k=64 trials (1,189 unique designs; same 64 noise streams for every design, so common random numbers across methods; mass and footprint are deterministic). The noise-free reference front is the non-dominated set of ALL re-evaluated designs (172 designs, HV_ref 1.1612 at ref 1.1, frozen gripper bounds). Gap = 1 - HV(re-evaluated set)/HV_ref. Paired exact Wilcoxon vs the tuned GA, Holm over the 5 other methods within each budget (same family as C1), mean paired difference ± 95% t-CI, d_z.

HV gap, mean ± 95% CI over 10 seeds (noise-free | headline noisy k=8 in brackets):

| method | gap@50 | gap@100 | gap@200 | gap@500 |
|---|---|---|---|---|
| BoTorch q=1 | 0.073 ± 0.039 (0.024) | 0.082 ± 0.034 (0.016) | 0.126 ± 0.049 (0.011) | 0.155 ± 0.067 (0.008) |
| BoTorch q=5 | 0.071 ± 0.028 (0.019) | 0.085 ± 0.037 (0.015) | 0.094 ± 0.036 (0.011) | 0.103 ± 0.030 (0.009) |
| GP-BO (ParEGO) | 0.078 ± 0.026 (0.050) | 0.099 ± 0.026 (0.029) | 0.133 ± 0.054 (0.013) | 0.188 ± 0.061 (0.006) |
| SA-NSGA-II | 0.058 ± 0.010 (0.025) | 0.047 ± 0.012 (0.012) | 0.112 ± 0.089 (0.007) | 0.157 ± 0.084 (0.006) |
| tuned GA | 0.119 ± 0.038 (0.100) | 0.087 ± 0.033 (0.045) | 0.099 ± 0.033 (0.011) | 0.178 ± 0.055 (0.004) |
| random | 0.206 ± 0.048 (0.197) | 0.146 ± 0.023 (0.147) | 0.113 ± 0.010 (0.117) | 0.092 ± 0.020 (0.088) |

Paired vs tuned GA, noise-free (negative = better than the GA):

| budget | method | Δgap ± CI | d_z | share of seeds better | p (Wilcoxon) | p Holm | headline noisy p Holm |
|---|---|---|---|---|---|---|---|
| 50 | BoTorch q=1 | -0.046 ± 0.059 | -0.55 | 0.8 | 0.1055 | 0.2109 | 0.0098 (-0.076) |
| 50 | BoTorch q=5 | -0.048 ± 0.050 | -0.69 | 0.8 | 0.0371 | 0.1113 | 0.0098 (-0.081) |
| 50 | GP-BO (ParEGO) | -0.041 ± 0.053 | -0.55 | 0.7 | 0.1055 | 0.2109 | 0.0273 (-0.050) |
| 50 | SA-NSGA-II | -0.061 ± 0.041 | -1.05 | 1.0 | 0.0020 | 0.0098 * | 0.0098 (-0.075) |
| 50 | random | +0.087 ± 0.054 | +1.16 | 0.0 | 0.0020 | 0.0098 * | 0.0098 (+0.097) |
| 100 | BoTorch q=1 | -0.005 ± 0.058 | -0.06 | 0.6 | 0.8457 | 1.0000 | 0.0098 (-0.029) |
| 100 | BoTorch q=5 | -0.002 ± 0.041 | -0.03 | 0.4 | 0.8457 | 1.0000 | 0.0117 (-0.029) |
| 100 | GP-BO (ParEGO) | +0.012 ± 0.035 | +0.25 | 0.5 | 0.4922 | 1.0000 | 0.2754 (-0.015) |
| 100 | SA-NSGA-II | -0.040 ± 0.041 | -0.70 | 0.8 | 0.0840 | 0.3359 | 0.0117 (-0.033) |
| 100 | random | +0.059 ± 0.037 | +1.16 | 0.2 | 0.0098 | 0.0488 * | 0.0098 (+0.102) |
| 200 | BoTorch q=1 | +0.027 ± 0.063 | +0.31 | 0.4 | 0.4316 | 1.0000 | 1.0000 (-0.000) |
| 200 | BoTorch q=5 | -0.005 ± 0.060 | -0.06 | 0.6 | 0.9219 | 1.0000 | 1.0000 (-0.000) |
| 200 | GP-BO (ParEGO) | +0.034 ± 0.062 | +0.40 | 0.4 | 0.3750 | 1.0000 | 0.9668 (+0.002) |
| 200 | SA-NSGA-II | +0.013 ± 0.105 | +0.09 | 0.7 | 0.6953 | 1.0000 | 0.3359 (-0.004) |
| 200 | random | +0.014 ± 0.036 | +0.29 | 0.3 | 0.3223 | 1.0000 | 0.0098 (+0.106) |
| 500 | BoTorch q=1 | -0.024 ± 0.098 | -0.17 | 0.5 | 0.9219 | 1.0000 | 0.0742 (+0.004) |
| 500 | BoTorch q=5 | -0.075 ± 0.070 | -0.76 | 0.8 | 0.0488 | 0.1953 | 0.0156 (+0.005) |
| 500 | GP-BO (ParEGO) | +0.010 ± 0.092 | +0.08 | 0.4 | 0.7695 | 1.0000 | 0.0293 (+0.002) |
| 500 | SA-NSGA-II | -0.022 ± 0.109 | -0.14 | 0.6 | 0.4316 | 1.0000 | 0.6953 (+0.001) |
| 500 | random | -0.086 ± 0.062 | -0.99 | 0.8 | 0.0098 | 0.0488 * | 0.0098 (+0.084) |

What changes: noise-free, only 4 Holm-significant differences vs the GA remain among the 20 (budget x method) tests: SA-NSGA-II @50 (-0.061); random @50 (+0.087); random @100 (+0.059); random @500 (-0.086). SA-NSGA-II is significantly better than the GA only at 50 sims; BoTorch q=1/q=5 and GP-BO are never significantly better (the noisy headline showed BoTorch q=1 better at 50 and 100 sims, p_Holm 0.010 each). Random is significantly WORSE than the GA at 50 and 100 sims and significantly BETTER at 500 sims (Holm p 0.049, borderline).
**The noise-free gap is not monotone in the budget** (e.g. BoTorch q=1 0.073 -> 0.082 -> 0.126 -> 0.155; tuned GA 0.119 -> 0.087 -> 0.099 -> 0.178): the more designs a run has evaluated, the more its noisy-front selection favours lucky k=8 draws, and re-evaluation exposes this (winner's curse). Random search, whose sets are large, is least affected. So noise-free gaps measure how well the reported front survives re-measurement, not progress of the search.

### (b) Recount over all 16 cells (4 tasks x 4 budgets): significantly better / significantly worse / not significant vs the tuned GA (Holm p < 0.05)

| method | gripper scoring | better | worse | n.s. | by task (better/worse/n.s. in easy, medium, spatial, gripper) |
|---|---|---|---|---|---|
| SA-NSGA-II | noisy k=8 (headline) | 6 | 0 | 10 | 4/0/0 ; 0/0/4 ; 0/0/4 ; 2/0/2 |
| SA-NSGA-II | noise-free k=64 | 5 | 0 | 11 | 4/0/0 ; 0/0/4 ; 0/0/4 ; 1/0/3 |
| BoTorch q=1 | noisy k=8 (headline) | 6 | 2 | 8 | 4/0/0 ; 0/0/4 ; 0/2/2 ; 2/0/2 |
| BoTorch q=1 | noise-free k=64 | 4 | 2 | 10 | 4/0/0 ; 0/0/4 ; 0/2/2 ; 0/0/4 |

(Both rows use the same Holm families; only the 4 gripper cells differ between the two scorings.)

### (c) Do the gripper crossover costs (fig_crossover) still hold?

**No: they must be marked as based on the noisy (k=8) HV.** `c1_crossover.py` defines c* from the number of simulations a method needs to reach the tuned GA's mean HV on the mean HV-vs-sims curve (5-sim grid). With noise-free scoring the curves are not monotone in the budget (F1), so 'sims needed to reach the GA's HV' is no longer meaningful: e.g. BoTorch q=1's noise-free HV at 50 sims (1.077) already exceeds the GA's at 200 sims (1.047), while at 500 sims it is lower (0.982). All four model-based methods already exceed the GA's noise-free HV@200 (1.047) at 50 sims (BoTorch q=1 1.077, q=5 1.079, GP-BO 1.071, SA-NSGA-II 1.094), so n_needed <= 50 and c* <= (overhead_m(50) - overhead_GA(200)) / 150 from the isolated timing runs: <= 0.59 s (BoTorch q=1), 0.44 s (q=5), 0.002 s (GP-BO), 0.003 s (SA-NSGA-II), versus 279 s / 394 s / never / 0.016 s on the noisy curves. That is an artefact of the non-monotone curves (the noise-free HV falls with the budget), not a finding that BO pays off at 1 s per simulation, so it is not comparable with the noisy c*. The noisy gripper values in the figure/table are: random c* = never (42% / 50% / 81% of bootstrap resamples never reached the target for BoTorch q=1 / q=5 / GP-BO, i.e. already fragile before this check). Recommendation: keep the gripper panel of fig_crossover but label it 'noisy k=8 HV' and add that the noise-free ranking differs (F1); the easy/medium/spatial crossover costs do not involve noisy HV (deterministic evaluators) and are unaffected. fig_crossover was NOT redrawn: a full noise-free curve would need k=64 re-evaluation at every grid budget (about 100 per run), which is outside this check.

## F2. Metric robustness: every cell where the winner or the Holm significance changed

Winner significance = Holm verdict of the winner vs the tuned GA under that metric (the GA itself is marked 'GA'). `Holm changes` lists methods whose better/worse/ns verdict vs the GA changed.

| metric | task | budget | old winner (sig.) | new winner (sig.) | Holm verdict changes (old -> new, p_Holm) |
|---|---|---|---|---|---|
| IGD+ | easy_mj | 100 | BoTorch q=5 (better) | BoTorch q=5 (better) (same) | GP-BO (ParEGO): ns -> better (0.557 -> 0.049) |
| IGD+ | easy_mj | 200 | BoTorch q=5 (better) | BoTorch q=1 (better) **changed** | - |
| IGD+ | gripper | 100 | SA-NSGA-II (better) | BoTorch q=5 (better) **changed** | GP-BO (ParEGO): ns -> better (0.275 -> 0.020); SA-NSGA-II: better -> ns (0.012 -> 0.064) |
| IGD+ | gripper | 500 | tuned GA (GA) | tuned GA (GA) (same) | BoTorch q=5: worse -> ns (0.016 -> 0.109); GP-BO (ParEGO): worse -> ns (0.029 -> 0.480) |
| IGD+ | medium_mj | 100 | BoTorch q=1 (ns) | BoTorch q=1 (ns) (same) | random: worse -> ns (0.020 -> 0.523) |
| IGD+ | spatial | 50 | SA-NSGA-II (ns) | tuned GA (GA) **changed** | - |
| IGD+ | spatial | 200 | SA-NSGA-II (ns) | tuned GA (GA) **changed** | - |
| gap at ref 1.2 | medium_mj | 100 | BoTorch q=1 (ns) | SA-NSGA-II (ns) **changed** | - |
| gap at ref 1.2 | medium_mj | 500 | BoTorch q=1 (ns) | SA-NSGA-II (ns) **changed** | - |

9 (metric, cell) rows changed. Does any change touch the three headline statements?

- **Easy-task BoTorch wins:** NO. BoTorch q=1 and q=5 are Holm-significantly better than the GA in all 8 (budget x variant) tests under the baseline (8/8), IGD+ (8/8) and HV@1.2 (8/8). The only easy-task change is GP-BO @100 (ns -> better under IGD+), which adds a win. The easy winner changes once (q5 -> q1 @200 under IGD+), both BoTorch.
- **Spatial BO losses:** NO. The number of significant 'worse than GA' verdicts for BoTorch q=1, q=5 and GP-BO on spatial is 8/12 under the baseline, 8/12 under IGD+ and 8/12 under HV@1.2, with identical cells. The spatial WINNER changes under IGD+ at 50 and 200 sims (SA-NSGA-II -> tuned GA; the GA is then the best by IGD+).
- **SA-NSGA-II never significantly worse than the GA:** NO change. SA-NSGA-II has 0 'worse' verdicts under the baseline, 0 under IGD+ and 0 under HV@1.2 (it loses one 'better' at gripper@100 under IGD+, p_Holm 0.012 -> 0.064).
- Other changes (all in the gripper/medium cells, none concerning the three statements): gripper@500 BoTorch q=5 and GP-BO 'worse' -> n.s. under IGD+; medium@100 random 'worse' -> n.s. under IGD+; winner changes under HV@1.2 at medium@100 and medium@500 (BoTorch q=1 -> SA-NSGA-II, no significance change); under IGD+ at easy@200, gripper@100, spatial@50/200.

## F3. Weighted conformal: unbounded intervals, finite widths, coverage with unbounded counted as NOT covered

Same refit as the C3 study (n_train = 200, optimiser-chosen designs sims n0..499, 10 seeds, 90% level; `scripts/review_c3_conformal.py`). An interval is unbounded when the weighted quantile is +inf (the test-point weight carries more than alpha of the total mass). The study's `cov90_weighted_cp` counts unbounded intervals as covered. Widths are 2 x q x sigma in raw objective units and as a share of the training range of that objective; medians of per-seed medians.

Share of unbounded weighted-conformal intervals (identical for GP and ensemble because the weights and calibration scores' quantile structure do not depend on the model's sigma scale, and they depend only on the weights):

| task | optimiser | GP | ensemble |
|---|---|---|---|
| easy_mj | BoTorch q=1 | 0.000 | 0.000 |
| easy_mj | BoTorch q=5 | 0.000 | 0.000 |
| easy_mj | GP-BO (ParEGO) | 0.000 | 0.000 |
| easy_mj | tuned GA | 0.010 | 0.010 |
| easy_mj | SA-NSGA-II | 0.000 | 0.000 |
| medium_mj | BoTorch q=1 | 0.159 | 0.159 |
| medium_mj | BoTorch q=5 | 0.136 | 0.136 |
| medium_mj | GP-BO (ParEGO) | 0.014 | 0.014 |
| medium_mj | tuned GA | 0.010 | 0.010 |
| medium_mj | SA-NSGA-II | 0.200 | 0.200 |

Median finite interval width (relative to the training range) and coverage, per task x optimiser x model x objective:

| task | optimiser | model | objective | width split (raw / rel) | width weighted, finite (raw / rel) | cov split | cov weighted, unbounded = covered | cov weighted, unbounded = NOT covered |
|---|---|---|---|---|---|---|---|---|
| easy_mj | BoTorch q=1 | DeepEnsemble | reach_miss | 0.211 / 0.239 | 0.217 / 0.251 | 0.935 | 0.942 | 0.942 |
| easy_mj | BoTorch q=1 | DeepEnsemble | sag_mm | 1.07 / 0.051 | 1.12 / 0.049 | 0.946 | 0.947 | 0.947 |
| easy_mj | BoTorch q=1 | DeepEnsemble | torque_Nm | 15.8 / 0.484 | 16.2 / 0.501 | 0.953 | 0.954 | 0.954 |
| easy_mj | BoTorch q=1 | GP | reach_miss | 0.18 / 0.210 | 0.199 / 0.234 | 0.923 | 0.949 | 0.949 |
| easy_mj | BoTorch q=1 | GP | sag_mm | 0.301 / 0.014 | 0.467 / 0.021 | 0.883 | 0.933 | 0.933 |
| easy_mj | BoTorch q=1 | GP | torque_Nm | 11.2 / 0.342 | 10.5 / 0.313 | 0.961 | 0.943 | 0.943 |
| easy_mj | BoTorch q=5 | DeepEnsemble | reach_miss | 0.217 / 0.257 | 0.229 / 0.269 | 0.943 | 0.951 | 0.951 |
| easy_mj | BoTorch q=5 | DeepEnsemble | sag_mm | 1.11 / 0.048 | 1.14 / 0.046 | 0.950 | 0.950 | 0.950 |
| easy_mj | BoTorch q=5 | DeepEnsemble | torque_Nm | 16.4 / 0.497 | 15.7 / 0.471 | 0.955 | 0.954 | 0.954 |
| easy_mj | BoTorch q=5 | GP | reach_miss | 0.18 / 0.212 | 0.201 / 0.232 | 0.935 | 0.962 | 0.962 |
| easy_mj | BoTorch q=5 | GP | sag_mm | 0.309 / 0.014 | 0.494 / 0.023 | 0.872 | 0.928 | 0.928 |
| easy_mj | BoTorch q=5 | GP | torque_Nm | 11.3 / 0.345 | 10.3 / 0.315 | 0.958 | 0.937 | 0.937 |
| easy_mj | GP-BO (ParEGO) | DeepEnsemble | reach_miss | 0.213 / 0.251 | 0.217 / 0.260 | 0.935 | 0.942 | 0.942 |
| easy_mj | GP-BO (ParEGO) | DeepEnsemble | sag_mm | 0.966 / 0.044 | 0.82 / 0.039 | 0.897 | 0.881 | 0.881 |
| easy_mj | GP-BO (ParEGO) | DeepEnsemble | torque_Nm | 13.5 / 0.416 | 13 / 0.399 | 0.940 | 0.933 | 0.933 |
| easy_mj | GP-BO (ParEGO) | GP | reach_miss | 0.163 / 0.190 | 0.186 / 0.216 | 0.911 | 0.939 | 0.939 |
| easy_mj | GP-BO (ParEGO) | GP | sag_mm | 0.297 / 0.012 | 0.334 / 0.014 | 0.851 | 0.876 | 0.876 |
| easy_mj | GP-BO (ParEGO) | GP | torque_Nm | 11 / 0.338 | 9.07 / 0.277 | 0.953 | 0.919 | 0.919 |
| easy_mj | tuned GA | DeepEnsemble | reach_miss | 0.216 / 0.250 | 0.215 / 0.253 | 0.902 | 0.920 | 0.910 |
| easy_mj | tuned GA | DeepEnsemble | sag_mm | 0.984 / 0.044 | 0.867 / 0.041 | 0.874 | 0.858 | 0.848 |
| easy_mj | tuned GA | DeepEnsemble | torque_Nm | 15.3 / 0.436 | 13 / 0.399 | 0.928 | 0.911 | 0.901 |
| easy_mj | tuned GA | GP | reach_miss | 0.164 / 0.199 | 0.184 / 0.214 | 0.888 | 0.924 | 0.915 |
| easy_mj | tuned GA | GP | sag_mm | 0.292 / 0.013 | 0.364 / 0.016 | 0.850 | 0.875 | 0.865 |
| easy_mj | tuned GA | GP | torque_Nm | 11.2 / 0.340 | 9.19 / 0.280 | 0.942 | 0.896 | 0.886 |
| easy_mj | SA-NSGA-II | DeepEnsemble | reach_miss | 0.184 / 0.214 | 0.188 / 0.217 | 0.926 | 0.925 | 0.925 |
| easy_mj | SA-NSGA-II | DeepEnsemble | sag_mm | 0.981 / 0.044 | 0.969 / 0.045 | 0.866 | 0.872 | 0.872 |
| easy_mj | SA-NSGA-II | DeepEnsemble | torque_Nm | 13.8 / 0.402 | 13.5 / 0.402 | 0.929 | 0.930 | 0.930 |
| easy_mj | SA-NSGA-II | GP | reach_miss | 0.156 / 0.180 | 0.165 / 0.195 | 0.914 | 0.930 | 0.930 |
| easy_mj | SA-NSGA-II | GP | sag_mm | 0.246 / 0.011 | 0.364 / 0.018 | 0.822 | 0.888 | 0.888 |
| easy_mj | SA-NSGA-II | GP | torque_Nm | 10.6 / 0.322 | 10 / 0.296 | 0.937 | 0.919 | 0.919 |
| medium_mj | BoTorch q=1 | DeepEnsemble | reach_miss | 0.377 / 0.390 | 0.384 / 0.397 | 0.916 | 0.928 | 0.769 |
| medium_mj | BoTorch q=1 | DeepEnsemble | sag_mm | 9.86 / 0.102 | 9.01 / 0.082 | 0.904 | 0.882 | 0.723 |
| medium_mj | BoTorch q=1 | DeepEnsemble | torque_Nm | 13.8 / 0.260 | 14.4 / 0.276 | 0.955 | 0.957 | 0.798 |
| medium_mj | BoTorch q=1 | GP | reach_miss | 0.242 / 0.251 | 0.27 / 0.280 | 0.877 | 0.918 | 0.759 |
| medium_mj | BoTorch q=1 | GP | sag_mm | 18.6 / 0.220 | 14.4 / 0.174 | 0.946 | 0.928 | 0.769 |
| medium_mj | BoTorch q=1 | GP | torque_Nm | 10.5 / 0.206 | 10.6 / 0.209 | 0.935 | 0.941 | 0.782 |
| medium_mj | BoTorch q=5 | DeepEnsemble | reach_miss | 0.379 / 0.393 | 0.395 / 0.409 | 0.902 | 0.919 | 0.784 |
| medium_mj | BoTorch q=5 | DeepEnsemble | sag_mm | 10.5 / 0.104 | 10.5 / 0.093 | 0.879 | 0.882 | 0.746 |
| medium_mj | BoTorch q=5 | DeepEnsemble | torque_Nm | 14 / 0.271 | 14 / 0.269 | 0.947 | 0.951 | 0.815 |
| medium_mj | BoTorch q=5 | GP | reach_miss | 0.253 / 0.261 | 0.269 / 0.278 | 0.854 | 0.898 | 0.762 |
| medium_mj | BoTorch q=5 | GP | sag_mm | 18.7 / 0.181 | 15 / 0.152 | 0.932 | 0.920 | 0.784 |
| medium_mj | BoTorch q=5 | GP | torque_Nm | 11.1 / 0.222 | 10.6 / 0.212 | 0.922 | 0.935 | 0.799 |
| medium_mj | GP-BO (ParEGO) | DeepEnsemble | reach_miss | 0.337 / 0.349 | 0.406 / 0.420 | 0.873 | 0.911 | 0.897 |
| medium_mj | GP-BO (ParEGO) | DeepEnsemble | sag_mm | 10.6 / 0.123 | 14.5 / 0.175 | 0.840 | 0.907 | 0.893 |
| medium_mj | GP-BO (ParEGO) | DeepEnsemble | torque_Nm | 12.2 / 0.235 | 14.6 / 0.228 | 0.908 | 0.928 | 0.915 |
| medium_mj | GP-BO (ParEGO) | GP | reach_miss | 0.221 / 0.229 | 0.246 / 0.254 | 0.838 | 0.890 | 0.876 |
| medium_mj | GP-BO (ParEGO) | GP | sag_mm | 16.5 / 0.212 | 15.3 / 0.217 | 0.875 | 0.890 | 0.876 |
| medium_mj | GP-BO (ParEGO) | GP | torque_Nm | 9.27 / 0.185 | 11.6 / 0.235 | 0.885 | 0.908 | 0.894 |
| medium_mj | tuned GA | DeepEnsemble | reach_miss | 0.253 / 0.262 | 0.298 / 0.308 | 0.842 | 0.877 | 0.867 |
| medium_mj | tuned GA | DeepEnsemble | sag_mm | 5.95 / 0.069 | 5.44 / 0.055 | 0.845 | 0.825 | 0.815 |
| medium_mj | tuned GA | DeepEnsemble | torque_Nm | 7.64 / 0.155 | 10 / 0.199 | 0.898 | 0.925 | 0.915 |
| medium_mj | tuned GA | GP | reach_miss | 0.158 / 0.163 | 0.178 / 0.184 | 0.808 | 0.845 | 0.835 |
| medium_mj | tuned GA | GP | sag_mm | 6.59 / 0.066 | 6.55 / 0.057 | 0.846 | 0.845 | 0.835 |
| medium_mj | tuned GA | GP | torque_Nm | 6.77 / 0.140 | 7.39 / 0.132 | 0.900 | 0.917 | 0.907 |
| medium_mj | SA-NSGA-II | DeepEnsemble | reach_miss | 0.367 / 0.380 | 0.388 / 0.401 | 0.903 | 0.940 | 0.740 |
| medium_mj | SA-NSGA-II | DeepEnsemble | sag_mm | 10.5 / 0.109 | 9.55 / 0.112 | 0.825 | 0.889 | 0.689 |
| medium_mj | SA-NSGA-II | DeepEnsemble | torque_Nm | 13.5 / 0.259 | 13.8 / 0.276 | 0.939 | 0.950 | 0.750 |
| medium_mj | SA-NSGA-II | GP | reach_miss | 0.232 / 0.240 | 0.237 / 0.245 | 0.846 | 0.924 | 0.724 |
| medium_mj | SA-NSGA-II | GP | sag_mm | 14.7 / 0.171 | 12 / 0.156 | 0.820 | 0.890 | 0.690 |
| medium_mj | SA-NSGA-II | GP | torque_Nm | 9.79 / 0.199 | 10.3 / 0.206 | 0.921 | 0.947 | 0.747 |

Joint coverage (all 3 objectives), mean over optimisers: easy_mj DeepEnsemble: split 0.792, weighted (unbounded covered) 0.792, weighted (unbounded NOT covered) 0.790; easy_mj GP: split 0.742, weighted (unbounded covered) 0.780, weighted (unbounded NOT covered) 0.778; medium_mj DeepEnsemble: split 0.720, weighted (unbounded covered) 0.770, weighted (unbounded NOT covered) 0.666; medium_mj GP: split 0.692, weighted (unbounded covered) 0.758, weighted (unbounded NOT covered) 0.654.
Marginal coverage, mean over optimisers/models/objectives: easy_mj: unbounded covered 0.923 vs NOT covered 0.921 (unbounded share 0.002); medium_mj: unbounded covered 0.909 vs NOT covered 0.805 (unbounded share 0.104).
Reading: in easy_mj weighted conformal is essentially always bounded (<= 1% except the tuned GA); in medium_mj 14-20% of the intervals for the BoTorch and SA-NSGA-II designs are unbounded (these optimisers move far from the random training distribution), so their reported weighted-conformal coverage is partly vacuous; counting unbounded intervals as not covered lowers marginal coverage in medium_mj by roughly the unbounded share, and below the 0.90 target for those optimisers.

## F4. LLM round-2 log (`llm_study/replies/log_round2.csv`; `log.csv` untouched)

27 round-2 sessions (3 models x 3 conditions x 3 reps). Date source: modification time of the saved round-2 reply file (the reply text contains no date); round-1 reply-file mtimes are 2026-11-18, matching the dates in `log.csv`, which supports using mtime as a date proxy. **Date range: 2026-11-23 to 2026-11-23 (a single day, 17:25:33-18:36:00 local file time).** Feedback files (the prompts that carry the simulator results back) have mtimes 2026-11-20 12:41:40 to 2026-11-23 17:57:00.

| model | condition | reps | reply file times (local) |
|---|---|---|---|
| claude | easy_named | 1, 2, 3 | 17:32:00 - 17:34:51 |
| claude | easy_obfuscated | 1, 2, 3 | 18:34:13 - 18:34:58 |
| claude | medium_named | 1, 2, 3 | 18:22:53 - 18:23:28 |
| gemini | easy_named | 1, 2, 3 | 17:25:33 - 17:27:24 |
| gemini | easy_obfuscated | 1, 2, 3 | 18:30:34 - 18:32:43 |
| gemini | medium_named | 1, 2, 3 | 18:21:54 - 18:24:10 |
| gpt | easy_named | 1, 2, 3 | 17:52:18 - 17:55:41 |
| gpt | easy_obfuscated | 1, 2, 3 | 18:35:19 - 18:36:00 |
| gpt | medium_named | 1, 2, 3 | 18:26:49 - 18:27:20 |

Still missing for round 2: model version string, thinking mode, tool-use flag (they are recorded only for round 1); file mtimes can reflect when a reply was saved/copied rather than generated.

