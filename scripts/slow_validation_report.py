"""Compare the projected wall-clock (isolated cheap-R4 overhead + n x measured isolated slow-evaluator cost) with the measured
wall-clock of (A) isolated slow runs and (B) 20-way parallel slow runs. Budget 100 sims. -> results/summary/slow_validation/report.csv"""
import glob, json, numpy as np, pandas as pd
D = "results/summary/slow_validation"; N = 100
def load(sub):
    rows = []
    for f in glob.glob(f"{D}/{sub}/runs/*.npz"):
        z = np.load(f)
        name = f.split("/")[-1][:-4]
        meth, seed = name.rsplit("_s", 1); meth = meth.replace("gripper_slow_", "").replace("gripper_", "")
        el, st = z["elapsed"], z["sim_time"]
        rows.append(dict(method=meth, seed=int(seed), wall=el[-1], sim=st.sum(), overhead=el[-1] - st.sum(), c_per_eval=st.mean()))
    return pd.DataFrame(rows)
A0, A, B = load("A0_cheap_isolated"), load("A_slow_isolated"), load("B_slow_parallel")
c_iso = A.c_per_eval.mean()
out = []
for m in sorted(set(A.method)):
    proj = A0[A0.method == m].overhead.mean() + N * c_iso            # projection from isolated cheap-run overhead + isolated sim cost
    a = A[A.method == m].wall.mean(); b = B[B.method == m]
    out.append(dict(method=m, projected_s=proj, isolated_slow_s=a, parallel_slow_mean_s=b.wall.mean(), parallel_slow_sd_s=b.wall.std(ddof=1),
                    n_parallel=len(b), proj_err_vs_isolated_pct=100 * (proj / a - 1), proj_err_vs_parallel_pct=100 * (proj / b.wall.mean() - 1),
                    parallel_sim_cost_s=b.c_per_eval.mean(), parallel_overhead_s=b.overhead.mean(), isolated_overhead_s=A[A.method == m].overhead.mean()))
R = pd.DataFrame(out); R.to_csv(f"{D}/report.csv", index=False)
pd.set_option("display.width", 220); print(f"isolated slow-evaluator cost: {c_iso:.3f} s/eval"); print(R.round(2).to_string(index=False))
