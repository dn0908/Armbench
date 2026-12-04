"""Pareto utilities and exact hypervolume for 2 and 3 objectives (minimisation)."""
from __future__ import annotations

import numpy as np


def nondominated_mask(F: np.ndarray) -> np.ndarray:
    F = np.asarray(F)
    n = len(F)
    mask = np.ones(n, bool)
    for i in range(n):
        if not mask[i]:
            continue
        dom = np.all(F <= F[i], 1) & np.any(F < F[i], 1)
        if dom.any():
            mask[i] = False
    return mask


def _hv2d(P: np.ndarray, ref: np.ndarray) -> float:
    P = P[np.all(P < ref, 1)]
    if len(P) == 0:
        return 0.0
    P = P[np.argsort(P[:, 0])]
    hv, best_y = 0.0, ref[1]
    for x, y in P:
        if y < best_y:
            hv += (ref[0] - x) * (best_y - y)
            best_y = y
    return hv


def hypervolume(F: np.ndarray, ref: np.ndarray) -> float:
    """Exact HV by slicing along the last objective. O(n^2 log n); fine for n <= few thousand."""
    F = np.asarray(F, float)
    ref = np.asarray(ref, float)
    F = F[np.all(F < ref, 1)]
    if len(F) == 0:
        return 0.0
    F = F[nondominated_mask(F)]
    if F.shape[1] == 2:
        return _hv2d(F, ref)
    if F.shape[1] != 3:
        raise ValueError("exact HV implemented for 2 or 3 objectives")
    F = F[np.argsort(F[:, 2])]
    hv = 0.0
    for i in range(len(F)):
        z_next = F[i + 1, 2] if i + 1 < len(F) else ref[2]
        if z_next > F[i, 2]:
            hv += _hv2d(F[: i + 1, :2], ref[:2]) * (z_next - F[i, 2])
    return hv
