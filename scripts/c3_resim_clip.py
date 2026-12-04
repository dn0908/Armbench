"""Re-simulation gap with predicted objectives CLIPPED at the ideal point (0 after normalisation) before computing the predicted HV (2026-11-29 fix: unclipped
surrogate means extrapolate below the ideal point and can give predicted HV above the 1.1^3 box).  Recomputes only the re-simulation part of every C3 unit with the
same seeds as scripts/c3_surrogate_study.py (so the true HV must match results/summary/c3/c3_resim.csv: reported as a check).
Output: results/summary/c3/c3_resim_clipped.csv.   usage: python scripts/c3_resim_clip.py [--workers 4]"""
import argparse, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.dirname(__file__))
import c3_surrogate_study as C
from robot_arm_bench.evaluator import default_n0
from robot_arm_bench.hv import hypervolume, nondominated_mask
from robot_arm_bench.instances import get_problem
from methods.base import nsga2_on_function, fast_nondominated_sort, to_u, to_x
from robot_arm_bench.protocol import MJ_BOUNDS
from robot_arm_bench.surrogates import GP, MLPEnsemble, MultiSurrogate

def unit(a):
    reg, s, ntr = a
    p = get_problem(reg); b = MJ_BOUNDS[reg]; p.f_ideal, p.f_nadir = np.array(b["ideal"]), np.array(b["nadir"])
    Xr, Fr = C.load(reg, "random", s); Ur = to_u(p, Xr); Utr, Ftr = Ur[:ntr], Fr[:ntr]; out = []
    mk = {"GP": lambda: MultiSurrogate(lambda: GP(p.n_var, refit_every=1, seed=s), 3), "DeepEnsemble": lambda: MultiSurrogate(lambda: MLPEnsemble(p.n_var, seed=s), 3)}
    for name, f in mk.items():
        sur = f().fit(Utr, Ftr); rng = np.random.default_rng([s, ntr, 11]); keep = fast_nondominated_sort(Ftr) == 0
        Uf, Ff, rank = nsga2_on_function(lambda Z: sur.predict(Z)[0], p.n_var, 80, 60, rng, init=Utr[keep]); Uf, Ff = Uf[rank == 0], Ff[rank == 0]
        if len(Uf) > 30: ix = rng.choice(len(Uf), 30, replace=False); Uf, Ff = Uf[ix], Ff[ix]
        Ft_true = p.evaluate(to_x(p, Uf)); Fn = p.normalise(Ff)
        hp_raw, hp = hypervolume(Fn, C.REF), hypervolume(np.clip(Fn, 0.0, None), C.REF); ht = hypervolume(p.normalise(Ft_true), C.REF)
        out.append(dict(regime=reg, seed=s, n_train=ntr, model=name, hv_pred=hp, hv_pred_unclipped=hp_raw, hv_true=ht, ratio=ht / max(hp, 1e-12), ratio_unclipped=ht / max(hp_raw, 1e-12),
                        hv_train=hypervolume(p.normalise(Ftr), C.REF), hv_train_plus_chosen=hypervolume(p.normalise(np.vstack([Ftr, Ft_true])), C.REF),
                        frac_pred_points_below_ideal=float((Fn < 0).any(1).mean()), n_front=len(Uf)))
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    jobs = [(r, s, n) for r in ("easy_mj", "medium_mj") for s in range(10) for n in (100, 200)]
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(a.workers) as pool: res = [r for o in pool.imap_unordered(unit, jobs) for r in o]
    D = pd.DataFrame(res); D.to_csv("results/summary/c3/c3_resim_clipped.csv", index=False)
    old = pd.read_csv("results/summary/c3/c3_resim.csv").merge(D, on=["regime", "seed", "n_train", "model"], suffixes=("_old", "_new"))
    print("max |true HV new - old| =", float((old.hv_true_new - old.hv_true_old).abs().max()), "| max |unclipped pred new - old| =", float((old.hv_pred_unclipped - old.hv_pred_old).abs().max()))
    print(D.groupby(["regime", "n_train", "model"])[["hv_pred_unclipped", "hv_pred", "hv_true", "ratio_unclipped", "ratio", "frac_pred_points_below_ideal"]].mean().round(3).to_string())
