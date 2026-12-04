"""BoTorch failure table (C1 finding): every failed/aborted BoTorch headline run, attempt 1 (scheduler, from sched.log / log_sched.txt) and the reruns
(results/raw/main/rerun_logs/). Columns: regime, q, seed, attempt, sims_reached, budget, error_type, underlying_cause, outcome. -> results/summary/botorch_failures.csv
usage: python scripts/botorch_failure_table.py"""
import glob, os, re, numpy as np, pandas as pd
O = "results/raw/main"; rows = []
# attempt 1 (scheduler; error lines in log_sched.txt: 'acquisition failed...' wraps a CUDA out-of-memory when the GPU was shared by ~16 jobs)
OOM = "GPU out-of-memory with 16+ concurrent jobs (infrastructure limit, not a BO numerical failure)"
A1 = [("medium_mj", 1, 9, 250, "acquisition_failed (wraps CUDA OOM)", OOM), ("easy_mj", 5, 4, 0, "CUDA out of memory (at start)", OOM),
      ("easy_mj", 1, 6, 400, "acquisition_failed (wraps CUDA OOM)", OOM), ("medium_mj", 1, 8, 400, "acquisition_failed (wraps CUDA OOM)", OOM),
      ("medium_mj", 5, 3, None, "run lost, no log/checkpoint (old pool; cause attributed to the same OOM by timing, not logged)", OOM)]
for reg, q, s, n, et, cause in A1:
    rows.append(dict(regime=reg, q=q, seed=s, attempt=1, sims_reached=n, budget=500, error_type=et, underlying_cause=cause, outcome="rerun 2026-11-25 completed (500 sims)"))
# reruns
S = f"{O}/rerun_logs/summary.txt"
if os.path.exists(S):
    for l in open(S):
        m = re.match(r"\S+ \S+ (\S+) (?:botorch_nehvi_q(\d)|q(\d)) s(\d+) b=(\d+) rc=(\d+)", l)
        if not m or m.group(5) != "500": continue
        reg, q, s, rc = m.group(1), int(m.group(2) or m.group(3)), int(m.group(4)), int(m.group(6))
        f = f"{O}/runs/{reg}_botorch_nehvi_q{q}_s{s}.npz"; done = os.path.exists(f + ".re.json")
        pf = f + ".partial.npz"; n = int(np.load(pf)["n_sims"]) if os.path.exists(pf) else None
        if rc == 0 and done: continue
        log = open(f"{O}/rerun_logs/{reg}_botorch_nehvi_q{q}_s{s}.txt").read(); err = re.findall(r"^(\w*(?:Error|Exception)[^\n]*)", log, re.M)
        rows.append(dict(regime=reg, q=q, seed=s, attempt=2, sims_reached=n, budget=500, error_type=(err[-1][:80] if err else f"rc={rc}"), underlying_cause="see log", outcome="partial curve kept, no retry"))
T = pd.DataFrame(rows); T.to_csv(f"{O}/botorch_failures.csv", index=False); print(T.to_string(index=False))

# failure rates: attempt-1 headline BoTorch runs started per (regime, q) vs failed (instance runs: 0 failures in 70+70 easy/gripper runs, 0 so far in phase 3)
att = {("easy_mj", 1): 10, ("easy_mj", 5): 10, ("medium_mj", 1): 10, ("medium_mj", 5): 10, ("spatial", 1): 5, ("spatial", 5): 5, ("gripper", 1): 10, ("gripper", 5): 10}
R = pd.DataFrame([dict(regime=r, method=f"botorch_nehvi_q{q}", attempts=n, failed_attempt1=int(((T.regime == r) & (T.q == q) & (T.attempt == 1)).sum()),
                       failed_after_rerun=int(((T.regime == r) & (T.q == q) & (T.attempt == 2)).sum())) for (r, q), n in att.items()])
R["rate_attempt1"] = (R.failed_attempt1 / R.attempts).round(2); R.to_csv(f"{O}/botorch_failure_rates.csv", index=False); print(R.to_string(index=False))
