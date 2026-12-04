"""Stage 3: (a) independent re-derivation of the headline HVs from the raw text, (b) iid random-search baseline at N,
(c) MuJoCo R1/R2 scoring, (d) controls (named vs obfuscated, diversity). CPU only, single process.
usage: OMP_NUM_THREADS=1 nice python scripts/llm_study/replies_extras.py"""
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
from robot_arm_bench.hv import hypervolume                                # noqa: E402
from robot_arm_bench.mujoco import arm as mjarm                           # noqa: E402
from robot_arm_bench.problems import PROBLEMS                             # noqa: E402
from robot_arm_bench.protocol import PRIMARY_REF, REFS, TEST_SEEDS        # noqa: E402

OUT = "llm_study/scores"
REF = REFS[PRIMARY_REF]
N = {"easy": 20, "medium": 25}
NUM = r"(-?\d+(?:\.\d+)?(?:[eE]-?\d+)?)"


def tci(x):
    x = np.asarray(x, float)
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def regex_designs(text, prompt, p):
    """Independent parser (regex, no json module). Returns array of raw design vectors in problem units."""
    if prompt.startswith("medium"):
        L = p.max_links
        out = []
        for m in re.finditer(r'"n_links"\s*:\s*' + NUM + r'\s*,\s*"lengths"\s*:\s*\[([^\]]*)\]\s*,\s*"widths"\s*:\s*\[([^\]]*)\]\s*,\s*"base_x"\s*:\s*' + NUM, text):
            n = int(round(float(m.group(1)))); ls = [float(v) for v in m.group(2).split(",")]; ws = [float(v) for v in m.group(3).split(",")]
            assert len(ls) == n and len(ws) == n
            x = p.xl.copy(); x[0] = n; x[1:1 + n] = ls; x[1 + L:1 + L + n] = ws; x[-1] = float(m.group(4))
            out.append(x)
        return np.array(out)
    keys = ["x1", "x2", "x3", "x4", "x5"] if "obf" in prompt else ["l1", "l2", "l3", "width", "base_x"]
    pat = r"\s*,\s*".join(rf'"{k}"\s*:\s*{NUM}' for k in keys)
    X = np.array([[float(v) for v in m.groups()] for m in re.finditer(pat, text)])
    if "obf" in prompt:
        X = p.xl + X * (p.xu - p.xl)
    return X


def main():
    runs = pd.read_csv(f"{OUT}/runs_scored.csv")
    pool = pd.read_csv(f"{OUT}/pool_info.csv").set_index("regime")
    comp = pd.read_csv(f"{OUT}/comparators.csv")
    # ---------------------------------------------------------------- (a) independent re-derivation
    rows = []
    for _, r in runs.iterrows():
        p = PROBLEMS[r.regime](); p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{r.regime}_bounds.npy")
        text = open(f"llm_study/replies/{r.model}/{r.prompt}_rep{r.rep}.md", encoding="utf-8").read()
        X = np.array([p.canonical(np.clip(x, p.xl, p.xu)) for x in regex_designs(text, r.prompt, p)])
        F = np.array([p.evaluate_one(x) for x in X])          # one at a time, fresh problem instance
        hv = hypervolume(p.normalise(F), REF)
        rows.append(dict(model=r.model, prompt=r.prompt, rep=r.rep, n_regex=len(X), hv_scored=r.hv_ref1_1, hv_rederived=hv,
                         absdiff=abs(hv - r.hv_ref1_1)))
    rd = pd.DataFrame(rows); rd.to_csv(f"{OUT}/rederivation_check.csv", index=False)
    print("re-derivation: max |dHV| =", rd.absdiff.max(), " n_regex!=n:", int((rd.n_regex != np.where(rd.prompt.str.startswith("medium"), 25, 20)).sum()))

    # ---------------------------------------------------------------- (b) iid random search at N (toy and MuJoCo) + (c) MuJoCo
    mj_rows, mj_comp, mj_des = [], [], []
    toy_rand = []
    for regime in ("easy", "medium"):
        n = N[regime]
        p = PROBLEMS[regime](); p.f_ideal, p.f_nadir = np.load(f"results/summary/v2/{regime}_bounds.npy")
        hv_pool = pool.loc[regime, "hv_pool_incl_llm"]
        hvs = []
        for s in TEST_SEEDS:
            X = np.array([p.canonical(x) for x in p.sample(n, np.random.default_rng([s, 4242]))])
            hvs.append(hypervolume(p.normalise(p.evaluate(X)), REF))
        hvs = np.array(hvs)
        toy_rand.append(dict(regime=regime, method="random_iid_new", budget=n, n_seeds=10, hv_mean=hvs.mean(), hv_ci95=tci(hvs),
                             gap_mean=(1 - hvs / hv_pool).mean(), gap_ci95=tci(1 - hvs / hv_pool), hv_per_seed=" ".join(f"{h:.5f}" for h in hvs),
                             note="fresh i.i.d. uniform draws (rng [seed,4242]); the saved 'random' runs start from the shared LHS"))
        # MuJoCo
        pm = mjarm.PROBLEMS_MJ[regime]() if hasattr(mjarm, "PROBLEMS_MJ") else mjarm.MJ_PROBLEMS[regime + "_mj"]()
        pm.f_ideal, pm.f_nadir = np.load(f"results/summary/v2/phase2/{regime}_mj_bounds.npy")
        def mj_eval(X):
            Fs, valid, why = [], [], []
            for x in X:
                o = pm._ev.evaluate_detail(x); Fs.append(o["F"]); valid.append(o["valid"]); why.append(o["reason"])
            return np.array(Fs), np.array(valid), why
        def mj_hv(F): return hypervolume(pm.normalise(F), REF)
        # comparators on MuJoCo (own draws; no saved MuJoCo method runs exist)
        lh = [mj_hv(mj_eval(initial_design(pm, s))[0]) for s in TEST_SEEDS]
        ri = [mj_hv(mj_eval(np.array([pm.canonical(x) for x in pm.sample(n, np.random.default_rng([s, 4242]))]))[0]) for s in TEST_SEEDS]
        hbF, _, _ = mj_eval(handbook_designs(pm))
        for nm, v in (("lhs_shared_init", lh), ("random_iid_new", ri)):
            mj_comp.append(dict(regime=regime, method=nm, budget=n, hv_mean=np.mean(v), hv_ci95=tci(v), hv_per_seed=" ".join(f"{h:.5f}" for h in v)))
        mj_comp.append(dict(regime=regime, method="handbook", budget=n, hv_mean=mj_hv(hbF), hv_ci95=float("nan"), hv_per_seed=f"{mj_hv(hbF):.5f}"))
        ds = pd.read_csv(f"{OUT}/designs_scored.csv"); ds = ds[ds.regime == regime]
        xcols = [f"x{j}" for j in range(p.n_var)]
        for (model, prompt, rep), g in ds.groupby(["model", "prompt", "rep"]):
            F, valid, why = mj_eval(g[xcols].values)
            toyF = g[["reach_miss", "torque_Nm", "sag_mm"]].values
            mj_rows.append(dict(regime=regime, model=model, prompt=prompt, rep=rep, hv_mj_ref1_1=mj_hv(F), hv_toy_ref1_1=hypervolume(p.normalise(toyF), REF),
                                n_invalid=int((~valid).sum()), invalid_reasons=";".join(sorted(set(w for w in why if w))),
                                spearman_torque_toy_vs_mj=float(stats.spearmanr(toyF[valid, 1], F[valid, 1])[0]) if valid.sum() > 2 else float("nan"),
                                mean_reach_toy=float(toyF[:, 0].mean()), mean_reach_mj=float(F[valid, 0].mean()) if valid.any() else float("nan")))
            for i in range(len(F)):
                mj_des.append(dict(regime=regime, model=model, prompt=prompt, rep=rep, idx=i, reach_miss_mj=F[i, 0], torque_mj=F[i, 1],
                                   sag_mj=F[i, 2], valid=bool(valid[i]), reason=why[i]))
    pd.concat([comp, pd.DataFrame(toy_rand)], ignore_index=True).to_csv(f"{OUT}/comparators.csv", index=False)
    mjr = pd.DataFrame(mj_rows); mjr.to_csv(f"{OUT}/mujoco_runs_scored.csv", index=False)
    pd.DataFrame(mj_des).to_csv(f"{OUT}/mujoco_designs_scored.csv", index=False)
    mjc = pd.DataFrame(mj_comp); mjc.to_csv(f"{OUT}/mujoco_comparators.csv", index=False)
    pd.set_option("display.width", 250)
    print(mjr.round(3).to_string()); print(mjc.drop(columns="hv_per_seed").round(4).to_string())

    # ---------------------------------------------------------------- (d) controls
    ctl = []
    for model, g in runs[runs.regime == "easy"].groupby("model"):
        a = g[g.prompt == "easy_named"].hv_ref1_1.values; b = g[g.prompt == "easy_obfuscated"].hv_ref1_1.values
        t = stats.ttest_ind(a, b, equal_var=False)
        d = a.mean() - b.mean(); se = np.sqrt(a.var(ddof=1) / 3 + b.var(ddof=1) / 3)
        dfree = se ** 4 / ((a.var(ddof=1) / 3) ** 2 / 2 + (b.var(ddof=1) / 3) ** 2 / 2)
        ctl.append(dict(model=model, hv_named=a.mean(), hv_obfuscated=b.mean(), diff_named_minus_obf=d,
                        ci95_lo=d - stats.t.ppf(0.975, dfree) * se, ci95_hi=d + stats.t.ppf(0.975, dfree) * se,
                        p_mw=stats.mannwhitneyu(a, b, method="exact").pvalue, p_welch=t.pvalue))
    ctl = pd.DataFrame(ctl); ctl.to_csv(f"{OUT}/named_vs_obfuscated.csv", index=False); print(ctl.round(4).to_string())
    lhsd = pd.read_csv(f"{OUT}/lhs_diversity.csv").groupby("regime").mean_pairwise_dist.mean()
    print("LHS mean pairwise distance (reference):", lhsd.to_dict())


if __name__ == "__main__":
    main()
