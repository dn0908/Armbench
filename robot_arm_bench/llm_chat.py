"""Parsing / repair of chat-generated LLM designs (llm_study/replies/<model>/<prompt>_rep<k>.md).

Repair rule (CLAUDE_CODE_LLM_CHAT.md): clip to bounds, drop malformed entries, never invent designs.
Every repair is returned in a log. Obfuscated easy prompt: x1..x5 in [0,1] map linearly to
[l1, l2, l3, width, base_x] over the problem bounds.
"""
from __future__ import annotations

import json
import os
import re

import numpy as np

TOL = 1e-9
EASY_KEYS = ["l1", "l2", "l3", "width", "base_x"]
OBF_KEYS = ["x1", "x2", "x3", "x4", "x5"]


def extract_json(text: str):
    """Return (obj, err). Finds the object that holds the "designs" list."""
    i = text.find('"designs"')
    if i < 0:
        return None, 'no "designs" key'
    starts = [m.start() for m in re.finditer(r"\{", text[:i])]
    for s in reversed(starts):
        try:
            obj, _ = json.JSONDecoder().raw_decode(text[s:])
            if isinstance(obj, dict) and "designs" in obj:
                return obj, None
        except json.JSONDecodeError:
            continue
    return None, "json decode failed"


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
        raise ValueError(f"non-numeric {v!r}")
    return float(v)


def parse_file(path: str, prompt: str, problem):
    """Returns dict(X=(n,n_var) canonical array of repaired designs, rows=per-entry log, requested, returned, ...)."""
    text = open(path, encoding="utf-8").read()
    obj, err = extract_json(text)
    out = dict(path=path, parse_error=err, returned=0, X=np.zeros((0, problem.n_var)), entries=[],
               rationales=[])
    if obj is None:
        return out
    ents = obj["designs"]
    out["returned"] = len(ents)
    L = problem.max_links
    keep, entries, rats = [], [], []
    for k, e in enumerate(ents):
        rec = dict(idx=k, status="ok", repairs=[], reason="")
        try:
            if not isinstance(e, dict):
                raise ValueError("entry is not an object")
            if prompt.startswith("easy_obfuscated"):
                u = np.array([_num(e[c]) for c in OBF_KEYS])
                raw = problem.xl + u * (problem.xu - problem.xl)     # linear map; out-of-[0,1] counts as out of bounds
            elif prompt.startswith("easy_named"):
                raw = np.array([_num(e[c]) for c in EASY_KEYS])
            else:  # medium_named
                n = _num(e["n_links"])
                ls, ws = e["lengths"], e["widths"]
                if not isinstance(ls, list) or not isinstance(ws, list):
                    raise ValueError("lengths/widths not lists")
                ls = [_num(v) for v in ls]; ws = [_num(v) for v in ws]
                if abs(n - round(n)) > TOL:
                    raise ValueError(f"non-integer n_links {n}")
                n = int(round(n))
                if n < 2 or n > problem.max_links:   # cannot be clipped without inventing a link -> drop
                    raise ValueError(f"n_links {n} outside [2,{problem.max_links}]")
                if len(ls) != n or len(ws) != n:
                    rec["list_len_mismatch"] = True
                    raise ValueError(f"list length mismatch: n_links={n}, len(lengths)={len(ls)}, len(widths)={len(ws)}")
                raw = np.zeros(problem.n_var)
                raw[:] = problem.xl
                raw[0] = n
                raw[1:1 + n] = ls
                raw[1 + L:1 + L + n] = ws
                raw[-1] = _num(e["base_x"])
        except (KeyError, ValueError, TypeError) as ex:
            rec.update(status="dropped", reason=f"malformed: {ex}")
            entries.append(rec)
            continue
        # active variables only are checked for bounds
        if problem.variable_links:
            n = int(round(raw[0]))
            active = np.zeros(problem.n_var, bool)
            active[0] = True; active[1:1 + n] = True; active[1 + L:1 + L + n] = True; active[-1] = True
        else:
            active = np.ones(problem.n_var, bool)
        x = raw.copy()
        lo, hi = problem.xl, problem.xu
        for j in np.flatnonzero(active):
            if j == 0 and problem.variable_links:
                continue
            if raw[j] < lo[j] - TOL or raw[j] > hi[j] + TOL:
                rec["repairs"].append(f"{problem.var_names[j]}={raw[j]:.4g} outside [{lo[j]:.3g},{hi[j]:.3g}] -> clipped")
            x[j] = np.clip(raw[j], lo[j], hi[j])
        rec["status"] = "repaired" if rec["repairs"] else "ok"
        entries.append(rec)
        keep.append(problem.canonical(x))
        rats.append(str(e.get("rationale", "")))
        rec["kept_row"] = len(keep) - 1
    out["X"] = np.array(keep) if keep else np.zeros((0, problem.n_var))
    out["entries"] = entries
    out["rationales"] = rats
    return out


def near_duplicates(problem, X, tol=0.02):
    """Exact (canonical equal) and near duplicates (max abs difference of active variables in unit-normalised
    design space <= tol). Returns (n_exact_dup_entries, n_near_dup_entries): entries that repeat an EARLIER one."""
    X = np.asarray(X)
    if len(X) == 0:
        return 0, 0
    U = (X - problem.xl) / (problem.xu - problem.xl)
    ex = nr = 0
    for i in range(1, len(X)):
        d = np.abs(U[:i] - U[i]).max(1)
        if np.any(d <= 1e-9):
            ex += 1
        elif np.any(d <= tol):
            nr += 1
    return ex, nr
