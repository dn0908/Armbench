"""Stage 1: parse every llm_study/replies response, write parse report. usage: python scripts/llm_study/replies_parse.py"""
import glob, json, os, re, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.problems import easy, medium
from robot_arm_bench.llm_chat import parse_file, near_duplicates

OUT = "llm_study/scores"; os.makedirs(OUT, exist_ok=True)
rows, repairs, parsed = [], [], {}
for f in sorted(glob.glob("llm_study/replies/*/*_rep*.md")):
    if f.endswith("_feedback.md") or "_round2" in f: continue
    model = f.split("/")[1]; base = os.path.basename(f)[:-3]
    prompt, rep = re.match(r"(.+)_rep(\d+)", base).groups()
    reg = "medium" if prompt.startswith("medium") else "easy"
    p = {"easy": easy, "medium": medium}[reg]()
    req = 25 if reg == "medium" else 20
    r = parse_file(f, prompt, p)
    ex, nr = near_duplicates(p, r["X"])
    ent = r["entries"]
    rows.append(dict(model=model, prompt=prompt, rep=int(rep), regime=reg, requested=req, returned=r["returned"],
        kept=len(r["X"]), dropped=sum(e["status"]=="dropped" for e in ent),
        repaired_entries=sum(e["status"]=="repaired" for e in ent),
        n_out_of_bound_values=sum(len(e["repairs"]) for e in ent),
        list_len_mismatch=sum(e.get("list_len_mismatch", False) for e in ent),
        exact_dups=ex, near_dups=nr, parse_error=r["parse_error"] or ""))
    for e in ent:
        if e["status"] != "ok":
            repairs.append(dict(model=model, prompt=prompt, rep=int(rep), idx=e["idx"], status=e["status"],
                                detail="; ".join(e["repairs"]) or e["reason"]))
    parsed[(model, prompt, int(rep))] = r
df = pd.DataFrame(rows); df.to_csv(f"{OUT}/parse_report.csv", index=False)
pd.DataFrame(repairs).to_csv(f"{OUT}/repairs.csv", index=False)
print(df.to_string()); print(); print(pd.DataFrame(repairs).to_string() if repairs else "no repairs")
