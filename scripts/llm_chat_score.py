"""Stage 2: score the chat-generated LLM designs (toy evaluators + MuJoCo R1/R2) and compare at equal budget.
Nothing from results/summary/v2 is re-run: comparator HVs are recomputed from the saved raw runs (npz) and cross-checked
against results/summary/v2/<regime>_curves.csv.   usage: OMP_NUM_THREADS=1 nice python scripts/llm_study/replies_score.py
CPU only, single process."""
from __future__ import annotations

import glob
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.evaluator import initial_design                      # noqa: E402
from robot_arm_bench.handbook import handbook_designs                     # noqa: E402
from robot_arm_bench.hv import hypervolume, nondominated_mask             # noqa: E402
from robot_arm_bench.llm_chat import near_duplicates, parse_file          # noqa: E402
from robot_arm_bench.metrics_v2 import igd_plus, pooled_front             # noqa: E402
from robot_arm_bench.mujoco import arm as mjarm                           # noqa: E402
from robot_arm_bench.problems import PROBLEMS                             # noqa: E402
from robot_arm_bench.protocol import PRIMARY_REF, REFS, TEST_SEEDS        # noqa: E402

OUT = "llm_study/scores"
REF = REFS[PRIMARY_REF]
N = {"easy": 20, "medium": 25}
os.makedirs(OUT, exist_ok=True)


def tci(x, conf=0.95):
    x = np.asarray(x, float)
    if len(x) < 2:
        return float("nan")
    return float(stats.t.ppf(0.5 + conf / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))


def hv_all(p, F):
    Fn = p.normalise(np.asarray(F))
    return {k: hypervolume(Fn, v) for k, v in REFS.items()}


def load_runs(regime):
    """method -> {seed: (X, F)} from the saved raw runs (main runs; BoTorch = Checkpoint-1 'legacy' code runs)."""
    runs = {}
    files = glob.glob(f"results/raw/v2_runs/{regime}_*_s*.npz") + glob.glob(f"results/summary/v2/legacy_botorch_v2code/{regime}_*_s*.npz")
    for f in sorted(files):
        name = os.path.basename(f)[len(regime) + 1:-4]
        m, s = name.rsplit("_s", 1)
        if m == "botorch_relaxed_q1":
            continue
        d = np.load(f)
        runs.setdefault(m, {})[int(s)] = (d["X"], d["F"])
    return runs


def pool_files(regime):
    """Every evaluated design of every method / seed / budget on the instance (as protocol.py)."""
    fs = (glob.glob(f"results/raw/v2_runs/{regime}_*_s*.npz") + glob.glob(f"results/summary/v2/legacy_botorch_v2code/{regime}_*_s*.npz")
          + glob.glob(f"results/summary/v2/legacy_relaxed_medium/{regime}_*_s*.npz"))
    return [np.load(f)["F"] for f in sorted(fs)]


def main():
    all_rows, des_rows, comp_rows, div_rows = [], [], [], []
    pool_info = []
    parsed = {}
    for regime in ("easy", "medium"):
        p = PROBLEMS[regime]()
        p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{regime}_bounds.npy")
        n = N[regime]
        runs = load_runs(regime)
        # ---------------------------------------------------------------- parse + evaluate LLM designs
        llm = {}
        for f in sorted(glob.glob("llm_study/replies/*/*_rep*.md")):
            if f.endswith("_feedback.md") or "_round2" in f:
                continue
            model = f.split("/")[1]
            prompt, rep = re.match(r"(.+)_rep(\d+)", os.path.basename(f)[:-3]).groups()
            if (regime == "medium") != prompt.startswith("medium"):
                continue
            r = parse_file(f, prompt, p)
            F = p.evaluate(r["X"])
            llm[(model, prompt, int(rep))] = dict(X=r["X"], F=F, rat=r["rationales"], parsed=r)
        hb_X = handbook_designs(p); hb_F = p.evaluate(hb_X)
        # LHS = the shared initial design of every method (same seeds 0-9)
        lhs = {s: p.evaluate(initial_design(p, s)) for s in TEST_SEEDS}
        # ---------------------------------------------------------------- pooled reference front (provisional)
        pool_methods = pool_files(regime)
        pool_all = pool_methods + [v["F"] for v in llm.values()] + [hb_F]
        front_m = pooled_front(p, pool_methods)
        front = pooled_front(p, pool_all)
        hv_pool_m, hv_pool = hypervolume(front_m, REF), hypervolume(front, REF)
        pool_info.append(dict(regime=regime, n_pool_designs=int(sum(len(x) for x in pool_all)),
                              front_size_methods_only=len(front_m), hv_pool_methods_only=hv_pool_m,
                              front_size_incl_llm=len(front), hv_pool_incl_llm=hv_pool,
                              llm_improves_pool=bool(hv_pool > hv_pool_m + 1e-12)))
        # ---------------------------------------------------------------- LLM runs
        for (model, prompt, rep), v in llm.items():
            F = v["F"]; Fn = p.normalise(F)
            hv = hv_all(p, F)
            nd_own = nondominated_mask(F)
            on_front = np.array([not np.any(np.all(front <= fn, 1) & np.any(front < fn, 1)) for fn in Fn])
            U = (v["X"] - p.xl) / (p.xu - p.xl)
            D = np.sqrt(((U[:, None] - U[None]) ** 2).sum(2))
            iu = np.triu_indices(len(U), 1)
            nl = sorted(set(int(round(x[0])) for x in v["X"])) if p.variable_links else []
            ex, nr = near_duplicates(p, v["X"])
            all_rows.append(dict(regime=regime, model=model, prompt=prompt, rep=rep, n_designs=len(F),
                                 hv_ref1_0=hv["ref1.0"], hv_ref1_1=hv["ref1.1"], hv_ref1_5=hv["ref1.5"],
                                 hv_gap=1 - hv["ref1.1"] / hv_pool, igd_plus=igd_plus(Fn, front),
                                 share_nondominated_in_run=float(nd_own.mean()),
                                 share_on_pooled_front=float(on_front.mean()), n_on_pooled_front=int(on_front.sum()),
                                 best_reach_miss=F[:, 0].min(), min_torque=F[:, 1].min(), min_sag=F[:, 2].min(),
                                 mean_pairwise_dist=float(D[iu].mean()), mean_dim_std=float(U.std(0).mean()),
                                 distinct_n_links=len(nl), n_links_values=" ".join(map(str, nl)),
                                 exact_dups=ex, near_dups=nr))
            for i in range(len(F)):
                des_rows.append(dict(regime=regime, model=model, prompt=prompt, rep=rep, idx=i,
                                     **{f"x{j}": v["X"][i, j] for j in range(p.n_var)},
                                     reach_miss=F[i, 0], torque_Nm=F[i, 1], sag_mm=F[i, 2],
                                     on_pooled_front=bool(on_front[i]), nondominated_in_run=bool(nd_own[i]),
                                     rationale=v["rat"][i] if i < len(v["rat"]) else ""))
        # ---------------------------------------------------------------- comparators at N and 2N
        def add(method, F_by_seed, budget, note=""):
            hvs = np.array([hypervolume(p.normalise(F), REF) for F in F_by_seed])
            comp_rows.append(dict(regime=regime, method=method, budget=budget, n_seeds=len(hvs), hv_mean=hvs.mean(),
                                  hv_ci95=tci(hvs), gap_mean=(1 - hvs / hv_pool).mean(), gap_ci95=tci(1 - hvs / hv_pool),
                                  hv_per_seed=" ".join(f"{h:.5f}" for h in hvs), note=note))
        for m, d in sorted(runs.items()):
            seeds = [s for s in TEST_SEEDS if s in d]
            if len(seeds) < 10:
                continue
            for b in (n, 2 * n):
                add(m, [d[s][1][:b] for s in seeds], b, "legacy Checkpoint-1 code" if m.startswith("botorch") else "")
        add("lhs_shared_init", [lhs[s] for s in TEST_SEEDS], n, "initial design shared by all methods")
        # cross-check (rule 5): methods' first n designs == shared LHS initial design
        chk = max(np.abs(runs["gp_bo"][s][1][:n] - lhs[s]).max() for s in TEST_SEEDS)
        # cross-check against the saved curves
        cur = pd.read_csv(f"results/summary/v2/{regime}_curves.csv")
        dev = 0.0
        for m, d in runs.items():
            for s in TEST_SEEDS:
                if s not in d:
                    continue
                for b in (n, 2 * n):
                    row = cur[(cur.method == m) & (cur.seed == s) & (cur.sims == b)]
                    if len(row):
                        dev = max(dev, abs(hypervolume(p.normalise(d[s][1][:b]), REF) - row["hv_ref1.1"].iloc[0]))
        hvh = hv_all(p, hb_F)
        comp_rows.append(dict(regime=regime, method="handbook", budget=n, n_seeds=1, hv_mean=hvh["ref1.1"], hv_ci95=float("nan"),
                              gap_mean=1 - hvh["ref1.1"] / hv_pool, gap_ci95=float("nan"), hv_per_seed=f"{hvh['ref1.1']:.5f}",
                              note="deterministic rule-of-thumb sizing (robot_arm_bench/handbook.py)"))
        pool_info[-1].update(lhs_equals_method_init_maxabs=float(chk), curves_vs_npz_maxabs_hv=float(dev))
        # random / LHS diversity reference
        for s in TEST_SEEDS:
            X0 = initial_design(p, s); U = (X0 - p.xl) / (p.xu - p.xl)
            D = np.sqrt(((U[:, None] - U[None]) ** 2).sum(2))
            div_rows.append(dict(regime=regime, source="lhs", seed=s, mean_pairwise_dist=float(D[np.triu_indices(n, 1)].mean())))
        pd.DataFrame({"x_" + c: handbook_designs(p)[:, j] for j, c in enumerate(p.var_names)}).assign(
            reach_miss=hb_F[:, 0], torque_Nm=hb_F[:, 1], sag_mm=hb_F[:, 2]).to_csv(f"{OUT}/handbook_{regime}.csv", index=False)
        np.save(f"{OUT}/pooled_front_{regime}.npy", front)
        parsed[regime] = (p, llm, front, hv_pool)

    runs_df = pd.DataFrame(all_rows)
    runs_df.to_csv(f"{OUT}/runs_scored.csv", index=False)
    pd.DataFrame(des_rows).to_csv(f"{OUT}/designs_scored.csv", index=False)
    comp = pd.DataFrame(comp_rows); comp.to_csv(f"{OUT}/comparators.csv", index=False)
    pd.DataFrame(pool_info).to_csv(f"{OUT}/pool_info.csv", index=False)
    pd.DataFrame(div_rows).to_csv(f"{OUT}/lhs_diversity.csv", index=False)

    # ---------------------------------------------------------------- per (model, prompt) summary + Mann-Whitney vs random at N
    srows = []
    for (regime, model, prompt), g in runs_df.groupby(["regime", "model", "prompt"]):
        n = N[regime]
        rnd = np.array(comp[(comp.regime == regime) & (comp.method == "random") & (comp.budget == n)].hv_per_seed.iloc[0].split(), float)
        lh = np.array(comp[(comp.regime == regime) & (comp.method == "lhs_shared_init")].hv_per_seed.iloc[0].split(), float)
        hbv = comp[(comp.regime == regime) & (comp.method == "handbook")].hv_mean.iloc[0]
        h = g.hv_ref1_1.values
        mw = stats.mannwhitneyu(h, rnd, alternative="two-sided", method="exact")
        mw_l = stats.mannwhitneyu(h, lh, alternative="two-sided", method="exact")
        srows.append(dict(regime=regime, model=model, prompt=prompt, n_reps=len(g), N=n,
                          hv_mean=h.mean(), hv_ci95=tci(h), gap_mean=g.hv_gap.mean(), gap_ci95=tci(g.hv_gap),
                          hv_ref1_0_mean=g.hv_ref1_0.mean(), hv_ref1_5_mean=g.hv_ref1_5.mean(), igd_plus_mean=g.igd_plus.mean(),
                          random_hv_mean=rnd.mean(), lhs_hv_mean=lh.mean(), handbook_hv=hbv,
                          p_mw_vs_random=mw.pvalue, U_vs_random=mw.statistic, p_mw_vs_lhs=mw_l.pvalue,
                          mean_best_reach_miss=g.best_reach_miss.mean(), share_on_pooled_front=g.share_on_pooled_front.mean(),
                          share_nondominated_in_run=g.share_nondominated_in_run.mean(),
                          mean_pairwise_dist=g.mean_pairwise_dist.mean(), distinct_n_links_mean=g.distinct_n_links.mean(),
                          exact_dups=g.exact_dups.sum(), near_dups=g.near_dups.sum(),
                          beats_handbook_reps=int((h > hbv).sum())))
    summ = pd.DataFrame(srows); summ.to_csv(f"{OUT}/summary.csv", index=False)
    print(pd.DataFrame(pool_info).T.to_string()); print()
    pd.set_option("display.width", 250)
    print(summ[["regime", "model", "prompt", "hv_mean", "hv_ci95", "gap_mean", "random_hv_mean", "lhs_hv_mean", "handbook_hv",
                "p_mw_vs_random", "share_on_pooled_front", "mean_pairwise_dist"]].round(4).to_string())
    print(); print(comp[comp.budget.isin([20, 25, 40, 50])][["regime", "method", "budget", "hv_mean", "hv_ci95", "gap_mean"]].round(4).to_string())
    return parsed


if __name__ == "__main__":
    main()
