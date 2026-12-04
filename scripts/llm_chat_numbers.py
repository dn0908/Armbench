"""Writes llm_study/scores/numbers.md: every number with its source file. All numbers MEASURED (toy / MuJoCo evaluators on the saved
designs and saved runs); nothing projected. HV gaps are PROVISIONAL (pooled reference front is rebuilt once at the end of Phase 4)."""
import pandas as pd, numpy as np
O = "llm_study/scores"
f = lambda x, d=3: "n/a" if pd.isna(x) else f"{x:.{d}f}"
L = ["# Chat-based LLM pilot (C5, zero-shot): numbers", "",
     "All numbers MEASURED. HV = hypervolume, normalised space, reference point 1.1 (protocol primary), toy evaluator unless stated. Gap = 1 - HV/HV(pooled front): PROVISIONAL.",
     "Reps = 3 per (model, prompt); CI = t-based 95% over reps (df = 2, wide); comparators = 10 test seeds (0-9).", ""]
pi = pd.read_csv(f"{O}/pool_info.csv"); L += ["## Pooled reference front (source: pool_info.csv; built by scripts/llm_study/replies_score.py)", "",
  "| regime | designs pooled | front size (methods only) | front size (+LLM, handbook) | HV pool (methods only) | HV pool (+LLM) | max abs diff LHS vs method init | max abs diff curves vs npz HV |", "|---|---|---|---|---|---|---|---|"]
for _, r in pi.iterrows(): L.append(f"| {r.regime} | {r.n_pool_designs} | {r.front_size_methods_only} | {r.front_size_incl_llm} | {f(r.hv_pool_methods_only,6)} | {f(r.hv_pool_incl_llm,6)} | {r.lhs_equals_method_init_maxabs:g} | {r.curves_vs_npz_maxabs_hv:g} |")
pr = pd.read_csv(f"{O}/parse_report.csv")
L += ["", "## Parsing (source: parse_report.csv, repairs.csv)", "", f"- files parsed: {len(pr)} / 27; parse errors: {int((pr.parse_error.fillna('')!='').sum())}; entries returned vs requested: {int(pr.returned.sum())} / {int(pr.requested.sum())}",
      f"- dropped (malformed): {int(pr.dropped.sum())}; repaired (clipped): {int(pr.repaired_entries.sum())}; out-of-bound values: {int(pr.n_out_of_bound_values.sum())}; list-length mismatches (medium): {int(pr.list_len_mismatch.sum())}",
      f"- exact duplicates: {int(pr.exact_dups.sum())}; near duplicates (max |dx| <= 0.02 of range): {int(pr.near_dups.sum())} (rows: " + ", ".join(f"{r.model}/{r.prompt}/rep{r.rep}={r.near_dups}" for _, r in pr[pr.near_dups > 0].iterrows()) + ")"]
rd = pd.read_csv(f"{O}/rederivation_check.csv"); L += ["", "## Re-derivation (rule 5; source: rederivation_check.csv)", "",
  f"- headline HVs recomputed from the raw response text with an independent regex parser and one-by-one evaluation: max |dHV| = {rd.absdiff.max():.2e} over {len(rd)} runs; design counts equal in all runs.",
  "- comparator HVs recomputed from saved npz runs equal results/summary/v2/<regime>_curves.csv at N and 2N (max abs diff above). Evaluators are deterministic, so no stochastic rerun applies."]
s = pd.read_csv(f"{O}/summary.csv"); L += ["", "## Per model and prompt at N (source: summary.csv)", "",
  "| regime | model | prompt | HV mean | 95% CI | gap (prov.) | IGD+ | p MW vs random/LHS@N | share designs on pooled front | beats handbook (reps) | mean pairwise dist | distinct n_links (mean) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for _, r in s.iterrows(): L.append(f"| {r.regime} | {r.model} | {r.prompt} | {f(r.hv_mean)} | ±{f(r.hv_ci95)} | {f(r.gap_mean)} | {f(r.igd_plus_mean,4)} | {f(r.p_mw_vs_random,4)} | {f(r.share_on_pooled_front)} | {int(r.beats_handbook_reps)}/{int(r.n_reps)} | {f(r.mean_pairwise_dist)} | {f(r.distinct_n_links_mean,2) if r.regime=='medium' else 'n/a'} |")
c = pd.read_csv(f"{O}/comparators.csv"); L += ["", "## Comparators at N and 2N (source: comparators.csv)", "",
  "Note: every saved method run starts from the shared LHS initial design of size N, so all methods (and the saved 'random') have IDENTICAL HV at N; 'random_iid_new' is a fresh independent uniform draw. BoTorch rows are the Checkpoint-1 (legacy) runs.", "",
  "| regime | method | budget | HV mean | 95% CI | gap (prov.) |", "|---|---|---|---|---|---|"]
for _, r in c.iterrows():
    L.append(f"| {r.regime} | {r.method} | {int(r.budget)} | {f(r.hv_mean)} | {f(r.hv_ci95)} | {f(r.gap_mean)} |")
n = pd.read_csv(f"{O}/named_vs_obfuscated.csv"); L += ["", "## Named vs obfuscated, easy (source: named_vs_obfuscated.csv)", "", "| model | HV named | HV obfuscated | difference | 95% CI (Welch) | p (MW exact) |", "|---|---|---|---|---|---|"]
for _, r in n.iterrows(): L.append(f"| {r.model} | {f(r.hv_named)} | {f(r.hv_obfuscated)} | {f(r.diff_named_minus_obf)} | [{f(r.ci95_lo)}, {f(r.ci95_hi)}] | {f(r.p_mw,3)} |")
ld = pd.read_csv(f"{O}/lhs_diversity.csv").groupby("regime").mean_pairwise_dist.mean()
L += ["", f"LHS reference diversity (mean pairwise distance in unit-normalised design space, 10 seeds; source lhs_diversity.csv): easy {ld['easy']:.3f}, medium {ld['medium']:.3f}"]
m = pd.read_csv(f"{O}/mujoco_runs_scored.csv"); mc = pd.read_csv(f"{O}/mujoco_comparators.csv"); L += ["", "## MuJoCo R1/R2 (source: mujoco_runs_scored.csv, mujoco_comparators.csv; MuJoCo bounds results/summary/v2/phase2/*_mj_bounds.npy)", "",
  "No saved MuJoCo method runs exist, so MuJoCo comparators are own draws (LHS shared init, iid random, handbook) and no pooled-front gap is computed.", "",
  "| regime | model | prompt | HV MuJoCo (mean of reps) | HV toy (same designs) | invalid designs (total) |", "|---|---|---|---|---|---|"]
for (rg, md, pt), g in m.groupby(["regime", "model", "prompt"]): L.append(f"| {rg} | {md} | {pt} | {f(g.hv_mj_ref1_1.mean())} | {f(g.hv_toy_ref1_1.mean())} | {int(g.n_invalid.sum())} |")
L += ["", "| regime | comparator (MuJoCo) | N | HV mean | 95% CI |", "|---|---|---|---|---|"]
for _, r in mc.iterrows(): L.append(f"| {r.regime} | {r.method} | {int(r.budget)} | {f(r.hv_mean)} | {f(r.hv_ci95)} |")
rc = pd.read_csv(f"{O}/rationale_check.csv"); t = rc[rc.type != "NONE"]; L += ["", "## Rationale check (source: rationale_check.csv; sample = rationale_sample.csv, seed 0, named prompts, causal-keyword filter)", "",
  "| model | sampled | testable | correct | share correct (of testable) |", "|---|---|---|---|---|"]
for md, g in rc.groupby("model"):
    tt = g[g.type != "NONE"]; L.append(f"| {md} | {len(g)} | {len(tt)} | {int((tt.correct.astype(str)=='True').sum())} | {(tt.correct.astype(str)=='True').mean():.2f} |")
L += ["", "Claim coding was done by hand (one line per claim in rationale_check.csv); n = 7-10 per model, so shares are indicative only."]
open(f"{O}/numbers.md", "w").write("\n".join(L) + "\n"); print("\n".join(L[-40:]))
