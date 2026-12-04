"""Rationale check: 10 causal-claim rationales per model (random sample, seed 0, from llm_study/scores/rationale_sample.csv),
each hand-coded below into a testable statement and checked on the toy evaluator (the quantity the evaluator defines; the
MuJoCo torque is a different quantity). Types:
  FD    : central finite difference (+/-5 % of the named variables) on the evaluator, sign must match the claim
  VAL   : a number the rationale states ("~13.7 Nm", "28/30"), compared with the evaluator (tolerance stated per claim)
  NONE  : no stated effect that the evaluator can test (descriptive / pure trade-off wording) -> excluded from the share
Run: python scripts/llm_study/replies_rationale.py   -> llm_study/scores/rationale_check.csv"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.problems import easy, medium

P = {"easy": easy(), "medium": medium()}
D = pd.read_csv("llm_study/scores/designs_scored.csv")
S = pd.read_csv("llm_study/scores/rationale_sample.csv")


def getx(model, prompt, rep, idx):
    r = D[(D.model == model) & (D.prompt == prompt) & (D.rep == rep) & (D.idx == idx)].iloc[0]
    reg = "medium" if prompt.startswith("medium") else "easy"
    return reg, np.array([r[f"x{j}"] for j in range(P[reg].n_var)])


def F(reg, x):
    return P[reg].evaluate_one(x)


def scale_w(reg, x, f, which=None):
    p = P[reg]; y = x.copy()
    if reg == "easy":
        y[3] = np.clip(x[3] * f, p.xl[3], p.xu[3])
    else:
        n = int(round(x[0])); L = p.max_links
        for j in range(n):
            if which is None or j in which:
                y[1 + L + j] = np.clip(x[1 + L + j] * f, p.xl[1 + L + j], p.xu[1 + L + j])
    return y


def scale_l(reg, x, f):
    p = P[reg]; y = x.copy()
    if reg == "easy":
        y[:3] = np.clip(x[:3] * f, p.xl[:3], p.xu[:3])
    else:
        n = int(round(x[0])); y[1:1 + n] = np.clip(x[1:1 + n] * f, p.xl[1:1 + n], p.xu[1:1 + n])
    return y


def fd(reg, x, mod, obj):
    """central difference of objective `obj` w.r.t. +/-5 % scaling by mod(x, f)"""
    return F(reg, mod(reg, x, 1.05))[obj] - F(reg, mod(reg, x, 0.95))[obj]


def rel(a, b): return abs(a - b) / max(abs(b), 1e-12)


def check(key, reg, x):
    """returns (type, claim_text, observed_text, correct or None)"""
    f = F(reg, x); miss, tau, sag = f
    L = float(x[:3].sum()) if reg == "easy" else float(x[1:1 + int(round(x[0]))].sum())
    W = lambda o: fd(reg, x, scale_w, o)
    Ln = lambda o: fd(reg, x, scale_l, o)
    k = key
    if k == ("claude", "medium_named", 1, 22): return "NONE", "strong taper, stiff root, light tip (descriptive)", "", None
    if k == ("claude", "easy_named", 1, 13):
        d = W(2); return "FD", "wider tube -> lower sag ('stiff, low sag')", f"d sag/d(+-5% width) = {d:+.3f} mm", d < 0
    if k == ("claude", "medium_named", 1, 6): return "NONE", "'heavy and stiff, long reach margin' (descriptive)", "", None
    if k == ("claude", "medium_named", 2, 1):
        dt, ds = W(1), W(2); ok = dt > 0 and ds < 0 and miss <= 1 / 30 + 1e-9
        return "FD", "lighter tubes: lower torque, higher sag; full coverage (miss<=1/30)", f"causal part {'TRUE' if dt>0 and ds<0 else 'FALSE'} (widening dTau={dt:+.3f}, dSag={ds:+.3f}); coverage part {'TRUE' if miss<=1/30+1e-9 else 'FALSE'} (miss={miss:.3f})", ok
    if k == ("claude", "medium_named", 2, 4):
        h = 0.10 + x[1]; return "VAL", "elbow 'well above' obstacle top 0.35 m (>=0.05 m clearance)", f"shoulder 0.10 + l1 = {h:.3f} m", h >= 0.40
    if k == ("claude", "medium_named", 2, 18):
        d = Ln(1); return "FD", "2-link 0.58 m, lower torque (shorter links -> lower torque)", f"dTau/d(+-5% lengths) = {d:+.3f}", d > 0
    if k == ("claude", "medium_named", 2, 10):
        return "VAL", "L=0.82 m loses the two farthest targets, keeps most (2/30 <= miss <= 0.5)", f"L={L:.3f}, miss={miss:.3f} ({miss*30:.0f}/30)", (2 <= round(miss * 30) and miss <= 0.5)
    if k == ("claude", "medium_named", 3, 0):
        return "VAL", "max reach incl. behind obstacle: miss = 1/30 (floor)", f"miss={miss:.3f}", abs(miss - 1 / 30) < 1e-9
    if k == ("claude", "easy_named", 2, 2):
        y = x.copy(); y[0] -= 0.015; y[1] -= 0.015; y[2] += 0.03
        ok = F(reg, y)[1] < tau and miss == 0
        return "FD", "shift length to l3 at constant L (motors inward): lower torque; full reach", f"torque {tau:.3f} -> {F(reg,y)[1]:.3f}; miss={miss:.3f}", ok
    if k == ("claude", "easy_named", 2, 11):
        return "VAL", "L=0.76 misses about 4 targets (3..5)", f"L={L:.3f}, misses {miss*30:.0f}", 3 <= round(miss * 30) <= 5
    if k == ("gemini", "medium_named", 2, 13):
        e1, e2 = rel(sag, 3.1), rel(tau, 13.7); n_ok = 30 * (1 - miss)
        return "VAL", "sag ~3.1 mm, torque ~13.7 Nm, reach ~25/30 (each within 20 %, reach within 2)", f"sag {sag:.2f} ({e1:.0%} off), tau {tau:.2f} ({e2:.0%} off), reach {n_ok:.0f}/30", e1 <= .2 and e2 <= .2 and abs(n_ok - 25) <= 2
    if k == ("gemini", "medium_named", 3, 0):
        db = F(reg, np.r_[x[:-1], x[-1] - 0.05]); d = abs(db[1] - tau) + abs(db[2] - sag)
        return "FD", "base_x chosen to minimise torque and sag (causal role of base_x)", f"|d tau|+|d sag| for base_x-0.05 = {d:.2e} (statics do not depend on base_x)", d > 1e-6
    if k == ("gemini", "easy_named", 3, 2):
        return "VAL", "full 30/30 reach", f"miss={miss:.3f}", miss == 0
    if k == ("gemini", "medium_named", 3, 24):
        return "VAL", "all 29 reachable targets (miss = 1/30)", f"miss={miss:.3f}", abs(miss - 1 / 30) < 1e-9
    if k == ("gemini", "easy_named", 3, 9):
        return "VAL", "28/30 reach (L=0.77) with sag < 3 mm", f"L={L:.3f}, reach {30*(1-miss):.0f}/30, sag={sag:.2f}", abs(30 * (1 - miss) - 28) < 1e-6 and sag < 3
    if k == ("gemini", "easy_named", 3, 7):
        return "VAL", "29/30 reach (L=0.825), sag ~3.45 mm (20 %)", f"reach {30*(1-miss):.0f}/30, sag={sag:.2f}", abs(30 * (1 - miss) - 29) < 1e-6 and rel(sag, 3.45) <= .2
    if k == ("gemini", "medium_named", 3, 20):
        d = W(2); return "FD", "stiff tapered arm suppresses bending (wider tubes -> lower sag); full-workspace reach (miss=1/30)", f"causal part {'TRUE' if d<0 else 'FALSE'} (dSag/d(width)={d:+.3f}); coverage part {'TRUE' if abs(miss-1/30)<1e-9 else 'FALSE'} (miss={miss:.3f})", d < 0 and abs(miss - 1 / 30) < 1e-9
    if k == ("gemini", "medium_named", 2, 17):
        n_ok = 30 * (1 - miss)
        return "VAL", "reach ~16-18/30 at ~8.0 Nm (torque within 15 %)", f"reach {n_ok:.0f}/30, tau={tau:.2f}", 15.5 <= n_ok <= 18.5 and rel(tau, 8.0) <= .15
    if k == ("gemini", "medium_named", 1, 4):
        p = P[reg]; d = p.decode(x); m, det = p.reach_miss(d["lengths"], d["base_x"], return_detail=True)
        far = int(np.sum(det["reached"] & (p.targets[:, 0] > 0.55)) if det else 0)
        return "VAL", "clears obstacle top to reach mid-right targets (some reached target has x>0.55)", f"reached targets with x>0.55: {far}", far > 0
    if k == ("gemini", "easy_named", 1, 12):
        return "VAL", "L=0.63 covers ~70 % (60-80 %) of targets, torque < 9 N m", f"reach {30*(1-miss):.0f}/30 ({1-miss:.0%}), tau={tau:.2f}", 0.6 <= 1 - miss <= 0.8 and tau < 9
    if k == ("gpt", "easy_named", 2, 15):
        r = D[(D.model == "gpt") & (D.prompt == "easy_named") & (D.rep == 2)]
        return "VAL", "very light: accepts reach penalty (miss>0) and torque in lowest quartile of that run", f"miss={miss:.3f}, tau={tau:.2f} vs run 25th pct {r.torque_Nm.quantile(.25):.2f}", miss > 0 and tau <= r.torque_Nm.quantile(.25)
    if k == ("gpt", "medium_named", 1, 21): return "NONE", "compact five-link, min tube mass, accepting penalties (descriptive)", "", None
    if k == ("gpt", "easy_named", 1, 3):
        dt, ds = W(1), W(2); return "FD", "stiffer (wider) tube: lower sag, higher torque", f"dTau={dt:+.3f}, dSag={ds:+.3f} for widening", dt > 0 and ds < 0
    if k == ("gpt", "medium_named", 1, 22):
        d = W(2); return "FD", "stiffer tapered tubing reduces beam deflection (widening -> lower sag)", f"dSag={d:+.3f}", d < 0
    if k == ("gpt", "medium_named", 3, 4):
        dt, ds = W(1), W(2); return "FD", "max-stiffness 2-link: sag benefit, mass (torque) penalty when widening", f"dTau={dt:+.3f}, dSag={ds:+.3f}", dt > 0 and ds < 0
    if k == ("gpt", "medium_named", 1, 2):
        d = fd(reg, x, lambda r, xx, f: scale_w(r, xx, f, which=[0]), 2); return "FD", "increased proximal stiffness (w1 up) lowers sag", f"dSag/d(w1)={d:+.3f}", d < 0
    if k == ("gpt", "easy_named", 2, 4):
        dt, ds = W(1), W(2); return "FD", "full coverage; widening reduces bending sag with moderate torque increase", f"miss={miss:.3f}, dTau={dt:+.3f}, dSag={ds:+.3f}", miss == 0 and dt > 0 and ds < 0
    if k == ("gpt", "medium_named", 3, 20): return "NONE", "'balances' proximal stiffness vs distal mass (trade-off wording)", "", None
    if k == ("gpt", "medium_named", 1, 13): return "NONE", "'balancing' mass against deflection (trade-off wording)", "", None
    if k == ("gpt", "easy_named", 3, 16):
        ds = W(2); return "FD", "~27/30 reach (miss 3/30 +-1) with stiffer tube lowering sag", f"reach {30*(1-miss):.0f}/30, dSag={ds:+.3f}", 2 <= round(miss * 30) <= 4 and ds < 0
    raise KeyError(k)


rows = []
for _, r in S.iterrows():
    key = (r.model, r.prompt, int(r.rep), int(r.idx))
    reg, x = getx(*key)
    t, claim, obs, ok = check(key, reg, x)
    rows.append(dict(model=r.model, prompt=r.prompt, rep=r.rep, idx=r.idx, rationale=r.rationale, type=t, claim_tested=claim,
                     observed=obs, correct=("" if ok is None else bool(ok))))
df = pd.DataFrame(rows); df.to_csv("llm_study/scores/rationale_check.csv", index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 90)
print(df[["model", "type", "claim_tested", "observed", "correct"]].to_string())
t = df[df.type != "NONE"]
print(t.groupby("model").correct.agg(["sum", "count"]).assign(share=lambda d: d["sum"] / d["count"]))
print("untestable per model:", df[df.type == "NONE"].groupby("model").size().to_dict())
