"""Handbook baseline v2 (2026-11-20, replaces the v1 fixed-fraction version; v1 in backups/phase2b/handbook.py).
A fair engineering rule-of-thumb sizing that USES THE INSTANCE (target cloud) but is never tuned on any result:

  * Base   : base_x that minimises the distance from the shoulder to the FARTHEST target (shoulder as close to the
             target cloud as the bound allows; searched on a 1-D grid over [xl, xu]).
  * Reach  : total length L = (1 + margin) * d_far, d_far = farthest-target distance from that shoulder;
             margins = 0.02, 0.05, 0.10, 0.20 (+0.30 medium)  -> 4 (easy) / 5 (medium) levels.
  * Links  : three equal links (3 = minimum for planar position + orientation), clipped to the bounds.
  * Width  : the smallest tube width whose closed-form tip deflection (Problem.statics, stretched worst case,
             1 kg payload) meets a sag limit of L/k, k = 500, 350, 250, 150, 100 (5 levels); the largest width if the
             limit cannot be met. Same width on every link.
  * No obstacle logic; no simulator reach evaluation; nothing tuned on test seeds or on any method's results.
easy: 4 x 5 = 20 designs, medium: 5 x 5 = 25 designs (= N). Deterministic: one value per instance.
"""
from __future__ import annotations

import numpy as np

MARGINS_EASY = [0.02, 0.05, 0.10, 0.20]
MARGINS_MEDIUM = [0.02, 0.05, 0.10, 0.20, 0.30]
SAG_K = [500, 350, 250, 150, 100]


def _base(problem):
    cand = np.linspace(problem.xl[-1], problem.xu[-1], 41)
    far = [np.max(np.linalg.norm(problem.targets - np.array([b, _shoulder_h()]), axis=1)) for b in cand]
    i = int(np.argmin(far))
    return float(cand[i]), float(far[i])


def _shoulder_h():
    from robot_arm_bench.problems import SHOULDER_H
    return SHOULDER_H


def _width_for_sag(problem, l, limit_mm, w_lo, w_hi):
    ws = np.linspace(w_lo, w_hi, 120)
    for w in ws:                                   # sag falls monotonically with width
        if problem.statics(l, np.full(len(l), w))[1] <= limit_mm:
            return float(w)
    return float(w_hi)


def handbook_designs(problem) -> np.ndarray:
    base, d_far = _base(problem)
    X = []
    margins = MARGINS_MEDIUM if problem.variable_links else MARGINS_EASY
    for m in margins:
        L = (1 + m) * d_far
        n = 3
        for k in SAG_K:
            if problem.variable_links:
                l = np.clip(np.full(n, L / n), problem.xl[1], problem.xu[1])
                w_lo, w_hi = problem.xl[1 + problem.max_links], problem.xu[1 + problem.max_links]
                w = _width_for_sag(problem, l, 1e3 * l.sum() / k, w_lo, w_hi)
                x = problem.xl.copy(); x[0] = n; x[1:1 + n] = l
                x[1 + problem.max_links:1 + problem.max_links + n] = w; x[-1] = base
            else:
                l = np.clip(np.full(n, L / n), problem.xl[:3], problem.xu[:3])
                w = _width_for_sag(problem, l, 1e3 * l.sum() / k, problem.xl[3], problem.xu[3])
                x = np.array([*l, w, base])
            X.append(problem.canonical(x))
    return np.array(X)
