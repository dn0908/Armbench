"""results/summary/FINAL_NUMBERS.md: every number the report needs, one line each, with n and 95% CI; all re-derived from saved raw runs / csvs by the scripts named in each header."""
import glob, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scipy import stats
A = "results/summary"; L = []
NAME = {"botorch_nehvi_q1": "BoTorch q=1", "botorch_nehvi_q5": "BoTorch q=5", "gp_bo": "GP-BO (numpy)", "sa_nsga2": "SA-NSGA-II", "pymoo_tuned": "tuned GA (pymoo)", "random": "random", "pymoo_p20": "GA pop 20"}
def ci(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    return x.mean(), (stats.t.ppf(.975, n - 1) * x.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan), n
def f(x, d=3):
    m, e, n = ci(x); return f"{m:.{d}f} ± {e:.{d}f} (n={n})" if np.isfinite(e) else f"{m:.{d}f} (n={n}, no CI)"
H = lambda t: L.extend(["", f"## {t}", ""])
L += ["# FINAL NUMBERS (generated 2026-11-29 by scripts/final_numbers.py; mean ± 95% t-CI over seeds unless stated; n = number of seeds/reps)", "",
      "Reference front for HV gaps = union of the final headline runs (6 methods x 10 seeds x all budgets per task), rebuilt 2026-11-29; HV at reference point 1.1; frozen MJ_BOUNDS normalisation."]
G = pd.read_csv(f"{A}/c1_gap_table.csv"); P = pd.read_csv(f"{A}/c1_pairwise.csv")
H("1. C1 HV gap per method, task and budget (analysis: scripts/c1_analysis.py)")
for r in G.itertuples(): L.append(f"- {r.regime} | {NAME[r.method]} | {r.budget} sims: HV gap {r.gap_mean:.3f} ± {r.gap_ci95:.3f} (n={r.n_seeds})")
H("2. C1 paired tests (Wilcoxon signed-rank, two-sided, exact; Holm within task x budget x reference; diff = gap(method) - gap(reference), negative = method better; d_z = paired effect size)")
for r in P.itertuples(): L.append(f"- {r.regime} | {r.budget} sims | {NAME[r.method]} vs {NAME[r.reference]}: Δgap {r.mean_diff_gap:+.3f}, d_z {r.d_z:+.2f}, better in {r.frac_better*100:.0f}% of seeds, p={r.p_wilcoxon:.4f}, p_Holm={r.p_holm:.4f}{' (significant)' if r.p_holm < .05 else ''} (n={r.n_pairs})")
H("3. Isolated timing runs (results/raw/timing; seed 0, 200 sims, one job at a time; n=1 run per cell, so no run-to-run CI; per-evaluation simulator cost is mean ± 95% CI over the 200 evaluations)")
for reg in ["easy_mj", "medium_mj", "spatial", "gripper"]:
    for m in ["random", "sa_nsga2", "gp_bo", "pymoo_tuned", "botorch_nehvi_q1", "botorch_nehvi_q5"]:
        d = np.load(f"results/raw/timing/runs/{reg}_{m}_s0.npz"); w = d["elapsed"][-1]; s = d["sim_time"]
        L.append(f"- {reg} | {NAME[m]}: wall-clock {w:.1f} s for 200 sims; simulator {s.sum():.1f} s ({1000*s.mean():.1f} ± {1000*stats.t.ppf(.975,len(s)-1)*s.std(ddof=1)/np.sqrt(len(s)):.1f} ms per evaluation, n=200); method overhead {w - s.sum():.1f} s ({(w - s.sum())/200:.3f} s per sim)")
for m in ["random", "sa_nsga2", "gp_bo", "pymoo_tuned", "botorch_nehvi_q1", "botorch_nehvi_q5"]:
    fp = f"results/raw/timing_slow/runs/gripper_slow_{m}_s0.npz"
    if os.path.exists(fp):
        d = np.load(fp); w = d["elapsed"][-1]; sx = d["sim_time"]
        L.append(f"- gripper_slow (~1 s/sim, isolated, seed 0, 200 sims, n=1) | {NAME[m]}: wall-clock {w:.1f} s; simulator {sx.sum():.1f} s ({1000*sx.mean():.0f} ms per evaluation, n=200); method overhead {w - sx.sum():.1f} s")
    else: L.append(f"- gripper_slow isolated | {NAME[m]}: NOT RUN (see DEVIATIONS.md)")
L.append("- per-evaluation simulator cost per task (mean ± 95% CI across the evaluations inside each timing run; pooled over the 6 methods = 1200 evaluations):")
for r in pd.read_csv(f"{A}/crossover_percost.csv").itertuples(): L.append(f"  - {r.task} | {r.method}: {r.mean_ms:.1f} ± {r.ci95_ms:.1f} ms (n={r.n_evals} evaluations)")
R = pd.read_csv("results/summary/slow_validation/report.csv")
for r in R.itertuples(): L.append(f"- APPENDIX (earlier validation run, gripper_slow, seed 100, 100 sims, BoTorch on CPU, n=1) | {NAME.get(r.method, r.method)}: wall-clock {r.isolated_slow_s:.1f} s (projected {r.projected_s:.1f} s, error {r.proj_err_vs_isolated_pct:+.1f}%); overhead {r.isolated_overhead_s:.1f} s")
H("3b. Cost-sweep crossover (scripts/c1_crossover.py): c* = simulation cost above which the method reaches the tuned GA's mean HV (target) in less wall-clock than the GA")
L.append("- wall-clock(c) = overhead(n_m) + n_m * c; n_m = sims the method needs on its mean headline curve (10 seeds) to reach the target; overhead from the isolated 200-sim timing run (n=1 run; beyond 200 sims a power-law extrapolation, marked projected); CI = bootstrap over the 10 seeds (500 resamples); 'never' = the method does not reach the target within the budget")
fmtc = lambda v: "never" if not np.isfinite(v) else (f"{v:.3g} s" if v >= 0.001 else "always (<1 ms)")
for r in pd.read_csv(f"{A}/crossover_cstar.csv").itertuples():
    ncs = "not reached" if not np.isfinite(r.sims_needed) else f"{r.sims_needed:.0f} sims (95% CI {r.sims_needed_ci_lo:.0f}-{r.sims_needed_ci_hi:.0f}; reached in {100*r.share_boot_reaching:.0f}% of resamples)"
    L.append(f"- {r.task} | target {r.target} (HV {r.target_hv:.3f}) | {r.method}: needs {ncs}; c* = {fmtc(r.c_star_s)} (bootstrap median {fmtc(r.c_star_boot_median)}, 95% CI {fmtc(r.c_star_ci_lo)} to {fmtc(r.c_star_ci_hi)}; never in {100*r.share_boot_never:.0f}% of resamples){'; overhead projected beyond 200 sims' if r.overhead_projected and np.isfinite(r.sims_needed) and r.sims_needed > 200 else ''}")
L.append("- formula check on the isolated gripper_slow runs (predicted = overhead of the fast-gripper isolated run at 200 sims + 200 x measured slow cost per evaluation):")
for r in pd.read_csv(f"{A}/crossover_validation.csv").itertuples(): L.append(f"  - {r.method}: predicted {r.predicted_s:.1f} s vs measured {r.measured_s:.1f} s ({r.error_pct:+.1f}%); overhead fast {r.overhead_fast_s:.1f} s vs slow {r.overhead_slow_measured_s:.1f} s; cost per evaluation {1000*r.slow_cost_per_eval_s:.0f} ms (n=1 run each)")
H("4. Reproduction: timing seed 0 vs headline seed 0 (first 200 sims)")
Rp = pd.read_csv(f"{A}/reproduction_timing_vs_headline.csv")
L.append(f"- identical designs and objectives bit for bit: {int(Rp.designs_identical.sum())} of {len(Rp)} (task, method) pairs; max |ΔHV@200| over all pairs = {Rp.hv_diff.abs().max():.2e}")
for r in Rp[~Rp.designs_identical].itertuples(): L.append(f"- differs: {r.regime} | {NAME[r.method]}: {r.n_designs_differing} of 200 designs differ (the last one; population truncation at the 200-sim budget), ΔHV@200 = {r.hv_diff:.2e}")
H("5. BoTorch failures (results/summary/botorch_failures.csv; appendix) and MuJoCo instability (scripts/final_checks.py)")
FR = pd.read_csv("results/summary/botorch_failure_rates.csv")
for r in FR.itertuples(): L.append(f"- {r.regime} | {NAME[r.method]}: attempt-1 failures {r.failed_attempt1}/{r.attempts} (rate {r.rate_attempt1:.2f}); failures after rerun {r.failed_after_rerun}. All attempt-1 failures = GPU out-of-memory with 16+ concurrent jobs (infrastructure limit, not a BO numerical failure)")
L.append("- BoTorch instance/phase-3 runs launched with <=8 concurrent jobs: 0 failures in 70 medium_mj instance + 140 easy/gripper instance + 10 spatial headline runs")
for r in pd.read_csv(f"{A}/instability_per_task.csv").itertuples(): L.append(f"- {r.regime}: penalty (invalid) designs {r.penalty_designs} of {r.headline_sims} headline sims ({100*r.penalty_share:.2f}%; frozen random-3000 invalid share {100*r.frozen_invalid_share_random3000:.2f}%); MuJoCo 'unstable QACC' warnings in logs: {r.unstable_qacc_warnings_logged} (lower bound; none produced non-finite objectives)")
L.append("- MuJoCo 'simulation is unstable' warnings in all saved logs: " + ", ".join(f"{r.file.split('/')[-1]}={r.n_warnings}" for r in pd.read_csv(f"{A}/mujoco_unstable_warnings_by_log.csv").itertuples()) + " (all gripper; BoTorch logs: 0)")
H("6. C3 surrogate trust (results/summary/c3; n_train=200 unless stated; fresh 500-point calibration per seed; mean over the 3 objectives per seed, then ± 95% CI over 10 seeds)")
M = pd.read_csv("results/summary/c3/c3_metrics.csv")
for ntr, sets in ((200, None), (100, "seq")):
    X = M[M.n_train == ntr]; S = X.groupby(["regime", "model", "test", "seed"])[["nrmse", "cov90", "width90", "auroc", "med_abs_err_frac", "auroc_uninformative", "cov90_split_cp", "cov90_weighted_cp", "w_ess_cal"]].mean().reset_index()
    for (reg, mod, t), g in S.groupby(["regime", "model", "test"]):
        if sets == "seq" and not t.endswith("|seq"): continue
        if sets is None and t.endswith("|seq"): continue
        nm = "random held-out" if t == "random" else f"{NAME[t.split('|')[0]]} chosen ({t.split('|')[1]})"
        s = f"- C3 n_train={ntr} | {reg} | {mod} | {nm}: raw cov90 {f(g.cov90)}; width90 {f(g.width90)}; split-CP cov {f(g.cov90_split_cp)}"
        if g.cov90_weighted_cp.notna().any(): s += f"; weighted-CP cov {f(g.cov90_weighted_cp)}; ESS of cal weights {f(g.w_ess_cal, 0)} of 500"
        s += f"; AUROC {f(g.auroc)}{' [mostly uninformative: median error <1% of range in ' + str(int(100*g.auroc_uninformative.mean())) + '% of objectives]' if g.auroc_uninformative.mean() > .5 else ''}; median |err|/range {f(g.med_abs_err_frac)}; nRMSE {f(g.nrmse)}"
        L.append(s)
Rs = pd.read_csv("results/summary/c3/c3_resim_clipped.csv")
for (ntr, reg, mod), g in Rs.groupby(["n_train", "regime", "model"]):
    L.append(f"- C3 re-simulation gap n_train={ntr} | {reg} | {mod}: predicted HV (objectives clipped at the ideal point) {f(g.hv_pred)}; true HV {f(g.hv_true)}; true/pred {f(g.ratio)} (unclipped: pred {f(g.hv_pred_unclipped)}, true/pred {f(g.ratio_unclipped)}); HV(train) {f(g.hv_train)}; HV(train+30 re-simulated) {f(g.hv_train_plus_chosen)}; share of predicted front points below the ideal point in >=1 objective {f(g.frac_pred_points_below_ideal)}")
L.append("- fix 2026-11-29: predicted objectives are clipped at the ideal point (0 after normalisation) before the predicted HV, because unclipped surrogate means extrapolate below the ideal point and gave predicted HV above the 1.1^3 = 1.331 box; true HV is of the re-simulated designs and unchanged")
H("7. LLM warm start (exploratory, n=3 reps; scripts/llm_warmstart_report.py; full table: llm_study/scores/warmstart.md)")
L += ["- (reproduced verbatim from llm_study/scores/warmstart.md)"] + [("  " + l) for l in open("llm_study/scores/warmstart.md").read().splitlines() if l.strip()]
H("8. C5 LLM chat study (llm_study/scores/numbers.md, round-2 key text)")
L += ["- full numbers: llm_study/scores/numbers.md (toy + MuJoCo, round 1 -> 2, random control, novelty, conventional methods at N and 2N); n=3 reps per model x prompt, descriptive."] + ["  " + l for l in open("llm_study/scores/round2_key_text.md").read().splitlines() if l.strip()]

import json
H("9. Why plot (scripts/why_fig.py): GP held-out nRMSE vs BoTorch q=1 advantage over the tuned GA at 200 sims")
L.append("- GP fit on the first 200 designs of each headline random run (10 seeds), tested on that run's remaining 300 designs (held-out); nRMSE = RMSE / range of the training objective, averaged over the 3 objectives (per-objective values below); advantage = gap(tuned GA) - gap(BoTorch q=1) at 200 sims, paired over the 10 seeds, positive = BoTorch better; checked against c1_gap_table.csv")
W = pd.read_csv(f"{A}/why_points.csv")
for r in W.itertuples():
    L.append(f"- {r.regime}: advantage {r.adv_mean:+.4f} ± {r.adv_ci95:.4f} (n=10; gap BoTorch {r.gap_botorch:.4f}, tuned GA {r.gap_ga:.4f}); GP nRMSE all designs {r.nrmse_all:.4f} ± {r.nrmse_all_ci95:.4f} (reach {r.nrmse_all_reach:.3f}, torque {r.nrmse_all_torque:.3f}, sag {r.nrmse_all_sag:.3f}); penalty designs excluded {r.nrmse_valid:.4f} ± {r.nrmse_valid_ci95:.4f} (train {r.n_train_valid_mean:.0f}, test {r.n_test_valid_mean:.0f} designs per seed)")
from scipy.stats import spearmanr
ra, rv = spearmanr(W.nrmse_all, W.adv_mean), spearmanr(W.nrmse_valid, W.adv_mean)
L.append(f"- Spearman rho across the 4 tasks: all designs {ra.statistic:.2f} (p={ra.pvalue:.2f}); penalty designs excluded {rv.statistic:.2f} (p={rv.pvalue:.2f}). n=4 points, so descriptive only; the spatial error is mostly the invalid-design (penalty) cliff; gripper's torque and sag are deterministic functions of the design (nRMSE ~0), its error is reach_miss noise")
H("10. Design figure and video (scripts/design_fig.py, scripts/arm_demo.py; easy_mj, seed 0)")
SEL = json.load(open(f"{A}/design_selected.json")); GL = json.load(open(f"{A}/design_gemini_choice.json"))["gemini"]
L.append(f"- Fronts at 200 sims (seed 0): BoTorch q=1 HV 1.009 (60 non-dominated), tuned GA HV 0.945 (48); Gemini set = highest HV of round 1+2 among Gemini's 6 easy_mj sets: {GL} (28 non-dominated). The Gemini set has 40 designs, not 200 simulations.")
for k, v in SEL.items(): L.append(f"- arm '{k}' (from the BoTorch q=1 front): reach_miss {v['F'][0]:.3f} ({v['n_reached']}/30 targets), torque {v['F'][1]:.2f} N·m, sag {v['F'][2]:.2f} mm; re-evaluated in MuJoCo and equal to the saved run")
L.append("- arm_demo.mp4 (25 s, 1280x720, 30 fps): compromise arm on the evaluator's scripted tour at real speed (1 s per segment); video tour peak torque 11.920 N·m vs evaluator 11.908 N·m (video samples the path more finely than the evaluator's 8 samples per segment)")
H("11. Feasibility-aware BoTorch q=1, spatial (scripts/feas_report.py; freeze exceptions, DEVIATIONS.md 2026-11-30 and part 2)")
FS = pd.read_csv(f"{A}/feas_summary.csv"); FP = pd.read_csv(f"{A}/feas_paired.csv"); FD = pd.read_csv(f"{A}/feas_per_seed.csv")
L.append("- variant (feas): objective GPs on valid designs only + separate GP on +1/-1 validity labels, P(valid) used as a qLogNEHVI outcome constraint; seeds 0-9. ablation (validonly): objective GPs on valid designs only, plain qLogNEHVI, NO classifier; seeds 0-9 (0-4 run 2026-11-30, 5-9 run 2026-12-02). Invalid designs still count as simulations; 200 sims, same 45-design LHS start as the headline; headline BoTorch q=1 and tuned GA = same seeds, first 200 sims of the headline runs")
for r in FS.itertuples():
    L.append(f"- {r.method}: HV gap @50/100/200 = {r.gap50:.3f} ± {r.gap50_ci95:.3f} / {r.gap100:.3f} ± {r.gap100_ci95:.3f} / {r.gap200:.3f} ± {r.gap200_ci95:.3f}; invalid share after the LHS start {r.invalid_after_init*100:.1f}% ± {r.invalid_after_init_ci95*100:.1f} (all 200: {r.invalid_all*100:.1f}%); overhead per sim {r.overhead_per_sim_s:.2f} s ± {r.overhead_per_sim_s_ci95:.2f} (per BO sim {r.overhead_per_bo_sim_s:.1f} s)")
for r in FP.itertuples():
    h = "" if pd.isna(r.holm_p) else f", Holm p={r.holm_p:.4f}"
    L.append(f"- paired ({r.a} - {r.b}) @{r.budget} [{r.family}]: gap diff {r.mean_diff_gap:+.4f} ± {r.ci95:.4f} (t CI, n={r.n}), {r.a} better in {r.n_better}/{r.n} seeds, exact Wilcoxon p={r.wilcoxon_p_exact:.4f}{h}, d_z {r.d_z:.2f}")
va = FD[FD.method == "validonly"].set_index("seed"); fe = FD[FD.method == "feas"].set_index("seed")
L.append("- ablation per seed (gap200 / invalid share after LHS): " + "; ".join(f"s{i}: {va.loc[i].gap200:.3f} / {va.loc[i].invalid_after_init*100:.1f}% (variant {fe.loc[i].gap200:.3f} / {fe.loc[i].invalid_after_init*100:.1f}%)" for i in va.index))
ok = [i for i in va.index if va.loc[i].invalid_after_init < .5]
L.append(f"- post-hoc (not pre-planned): ablation seed(s) with >50% invalid proposals: {[i for i in va.index if i not in ok]}; mean gap200 over the other {len(ok)} seeds: ablation {va.loc[ok].gap200.mean():.3f} vs variant {fe.loc[ok].gap200.mean():.3f}")
L.append("- caveats: variant and ablation n=10 (exact Wilcoxon minimum p = 0.002); Holm is over two comparisons per family (variant vs headline / vs tuned GA; ablation vs variant / vs headline); ablation vs tuned GA and the option-C rows (n=5, trust-region + classifier, TuRBO-style, NOT MORBO) are uncorrected and exploratory; overhead measured with 5 concurrent GPU jobs (and an unrelated job with ~10 CPU processes on the machine for part of the time) vs 8-16 for the headline runs, so overhead comparisons are not clean (isolated spatial q1 timing in results/raw/timing/ is the reference); the feasibility model did not lower the average invalid share (see rows above; P(valid) at proposals was ~0.98 on average in the first 5 seeds); the ablation shows what the classifier does: see the per-seed line for any ablation seed that kept proposing invalid designs (valid-only GPs never see invalid designs, so nothing steers them away from that region)")
open(f"{A}/FINAL_NUMBERS.md", "w").write("\n".join(L) + "\n"); print(len(L), "lines")
