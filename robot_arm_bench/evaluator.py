"""Budget accounting shared by every method (CLAUDE.md rule 3, Phase-1 fixes 6 and 8).

SimBudget wraps a problem. Every *new* design (after canonicalisation) costs one
true simulation; a proposal that canonicalises to an already simulated design is
a duplicate: it is answered from the cache, costs nothing and is counted in
`n_dup`. `X` / `F` hold exactly the true simulations in the order spent.

initial_design: one Latin hypercube per (problem, seed), identical for every
method (size n0 = max(20, 2*n_var+1): easy 20, medium 25).
"""
from __future__ import annotations

import os
import time

import numpy as np


def default_n0(problem) -> int:
    return max(20, 2 * problem.n_var + 1)


def lhs(n, d, rng):
    cut = (np.arange(n)[:, None] + rng.random((n, d))) / n
    for j in range(d):
        cut[:, j] = cut[rng.permutation(n), j]
    return cut


def initial_design(problem, seed, n0=None):
    """Canonical physical-unit designs (n0, n_var); same for every method."""
    n0 = n0 or default_n0(problem)
    rng = np.random.default_rng([seed, 777])
    U = lhs(n0, problem.n_var, rng)
    X = problem.xl + U * (problem.xu - problem.xl)
    return np.array([problem.canonical(x) for x in X])


class BudgetExhausted(RuntimeError):
    pass


class SimBudget:
    # set per process by the runner: progress lines go to <progress_dir>/<tag>.log every `progress_every` sims
    progress_dir, progress_tag, progress_every = None, None, 10
    # partial checkpoint (added 2026-11-24): every `ckpt_every` sims write X, F and timing to ckpt_path (atomic: tmp + os.replace)
    ckpt_path, ckpt_every = None, 25

    def __init__(self, problem, budget):
        self.p, self.budget = problem, int(budget)
        self.X, self.F, self._cache = [], [], {}
        self.n_dup = 0
        self._t0 = time.perf_counter()
        self.t_elapsed, self.t_sim = [], []

    def _checkpoint(self):
        if self.ckpt_path and self.n_sims % self.ckpt_every == 0:
            tmp = self.ckpt_path + ".tmp.npz"
            np.savez(tmp, X=np.array(self.X), F=np.array(self.F), elapsed=np.array(self.t_elapsed), sim_time=np.array(self.t_sim),
                     n_sims=self.n_sims, budget=self.budget)
            os.replace(tmp, self.ckpt_path)

    def _log(self):
        if self.progress_dir and self.progress_tag and self.n_sims % self.progress_every == 0:
            with open(os.path.join(self.progress_dir, self.progress_tag + ".log"), "a") as f:
                f.write(f"{time.strftime('%H:%M:%S')} sims {self.n_sims}/{self.budget} "
                        f"elapsed {time.perf_counter() - self._t0:.0f}s dup {self.n_dup}\n")

    @property
    def n_sims(self):
        return len(self.F)

    @property
    def remaining(self):
        return self.budget - self.n_sims

    def evaluate(self, X):
        out = []
        for x in np.atleast_2d(X):
            x = self.p.canonical(x)
            k = x.tobytes()
            if k in self._cache:
                self.n_dup += 1
                out.append(self._cache[k])
                continue
            if self.n_sims >= self.budget:
                raise BudgetExhausted
            t_a = time.perf_counter()
            f = np.asarray(self.p.evaluate(x[None])[0])
            t_b = time.perf_counter()
            self.t_sim.append(t_b - t_a); self.t_elapsed.append(t_b - self._t0)
            self._cache[k] = f
            self.X.append(x)
            self.F.append(f)
            out.append(f)
            self._log()
            self._checkpoint()
        return np.array(out)

    def result(self, meta=None):
        meta = dict(meta or {})
        meta["n_dup"] = self.n_dup
        return {"X": np.array(self.X), "F": np.array(self.F), "meta": meta}
