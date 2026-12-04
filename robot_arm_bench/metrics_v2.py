"""PROPOSED metrics (not frozen; see DEVIATIONS.md). Raw hypervolume under robot_arm_bench/protocol.py is unchanged and kept.

Problems with raw HV for cross-regime comparison
  * Its scale depends on each regime's random-sample nadir, so 0.95 in easy and 0.85 in medium are not comparable.
  * Torque / sag are power laws; with linear normalisation a handful of extreme-light, extreme-slender designs
    dominate the range (nadir = 90th percentile of random designs) and designs beyond the nadir are clipped away.

Proposal
  1. hv_gap  = 1 - HV(run) / HV(pooled reference front), same normalisation and reference point as the protocol.
     The pooled reference front is the non-dominated set of EVERY evaluated design of every method and seed on that
     instance (including library and ablation variants), computed after the runs, used only for analysis.
     gap = 0 means the run matches the best known front; it is in [0, 1] and comparable across regimes.
  2. igd_plus to the pooled front (Ishibuchi 2015) as a second, indicator that does not depend on the reference point.
  3. optional log-normalisation of torque and sag (normalise_log), used as a sensitivity check of rankings.
"""
from __future__ import annotations

import numpy as np

from .hv import hypervolume, nondominated_mask


def pooled_front(problem, F_runs):
    """F_runs: iterable of raw objective arrays. Returns non-dominated set in normalised space."""
    Fn = problem.normalise(np.vstack(list(F_runs)))
    Fn = Fn[np.all(Fn < 1.5, 1)]
    return Fn[nondominated_mask(Fn)]


def hv_gap(problem, F, pooled_hv, ref):
    return 1.0 - hypervolume(problem.normalise(F), ref) / max(pooled_hv, 1e-12)


def igd_plus(Fn, front):
    """Mean over reference-front points of the smallest modified distance to the approximation."""
    Fn = np.asarray(Fn); front = np.asarray(front)
    d = np.sqrt((np.maximum(Fn[None, :, :] - front[:, None, :], 0.0) ** 2).sum(2))
    return float(d.min(1).mean())


def normalise_log(problem, F, floor=1e-3):
    """Same ideal / nadir as the protocol, but torque and sag measured on a log scale."""
    F = np.asarray(F, float)
    lo, hi = problem.f_ideal, problem.f_nadir
    out = np.empty_like(F)
    out[:, 0] = (F[:, 0] - lo[0]) / (hi[0] - lo[0])
    for j in (1, 2):
        out[:, j] = (np.log(np.maximum(F[:, j], 1e-12)) - np.log(lo[j])) / (np.log(hi[j]) - np.log(lo[j]))
    return out
