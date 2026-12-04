"""Budget-matched design-search methods.

Every method has the signature
    run(problem, budget, seed, **kw) -> dict(X=..., F=..., meta=...)
where X, F hold exactly `budget` true simulations in the order they were
spent, so search curves (HV vs simulations used) are comparable.

Search happens in the unit cube; designs are mapped to physical units with
problem.xl / problem.xu and passed through problem.canonical (inactive links).
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm

from robot_arm_bench.evaluator import SimBudget, initial_design, lhs, default_n0  # noqa: F401
from robot_arm_bench.surrogates import GP, MultiSurrogate


# ---------------------------------------------------------------- helpers
def to_x(problem, U):
    U = np.clip(np.atleast_2d(U), 0, 1)
    X = problem.xl + U * (problem.xu - problem.xl)
    return np.array([problem.canonical(x) for x in X])


def to_u(problem, X):
    return (np.atleast_2d(X) - problem.xl) / (problem.xu - problem.xl)


# ---------------------------------------------------- NSGA-II machinery
def fast_nondominated_sort(F):
    n = len(F)
    le = np.all(F[:, None, :] <= F[None, :, :], 2)
    lt = np.any(F[:, None, :] < F[None, :, :], 2)
    dom = le & lt                       # dom[i, j]: i dominates j
    n_dom = dom.sum(0)
    rank = np.full(n, -1)
    front = np.where(n_dom == 0)[0]
    r = 0
    while len(front):
        rank[front] = r
        n_dom = n_dom - dom[front].sum(0)
        n_dom[rank >= 0] = -1
        front = np.where(n_dom == 0)[0]
        r += 1
    return rank


def crowding(F):
    n, m = F.shape
    d = np.zeros(n)
    if n <= 2:
        return np.full(n, np.inf)
    for j in range(m):
        o = np.argsort(F[:, j])
        span = F[o[-1], j] - F[o[0], j] + 1e-12
        d[o[0]] = d[o[-1]] = np.inf
        d[o[1:-1]] += (F[o[2:], j] - F[o[:-2], j]) / span
    return d


def survive(F, k):
    rank = fast_nondominated_sort(F)
    keep = []
    for r in range(rank.max() + 1):
        idx = np.where(rank == r)[0]
        if len(keep) + len(idx) <= k:
            keep.extend(idx)
        else:
            cd = crowding(F[idx])
            keep.extend(idx[np.argsort(-cd)[: k - len(keep)]])
            break
    keep = np.array(keep)
    return keep, rank[keep], crowding(F[keep])


def tournament(rank, cd, n, rng):
    a, b = rng.integers(len(rank), size=(2, n))
    better = (rank[a] < rank[b]) | ((rank[a] == rank[b]) & (cd[a] > cd[b]))
    return np.where(better, a, b)


def sbx_pm(P, rng, eta_c=15.0, eta_m=20.0, p_c=0.9, pm_mult=1.0):
    n, d = P.shape
    C = P.copy()
    for i in range(0, n - 1, 2):
        if rng.random() > p_c:
            continue
        a, b = P[i], P[i + 1]
        u = rng.random(d)
        beta = np.where(u <= 0.5, (2 * u) ** (1 / (eta_c + 1)),
                        (1 / (2 * (1 - u))) ** (1 / (eta_c + 1)))
        swap = rng.random(d) < 0.5
        c1 = 0.5 * ((1 + beta) * a + (1 - beta) * b)
        c2 = 0.5 * ((1 - beta) * a + (1 + beta) * b)
        C[i] = np.where(swap, c2, c1)
        C[i + 1] = np.where(swap, c1, c2)
    pm = min(1.0, pm_mult / d)
    u = rng.random((n, d))
    delta = np.where(u < 0.5, (2 * u) ** (1 / (eta_m + 1)) - 1,
                     1 - (2 * (1 - u)) ** (1 / (eta_m + 1)))
    C = C + (rng.random((n, d)) < pm) * delta
    return np.clip(C, 0, 1)


def sbx_pm_bounded(P, rng, eta_c=15.0, eta_m=20.0, p_c=0.9, pm_mult=1.0, prob_var=0.5):
    """Bound-aware operators as in Deb's reference code / pymoo (unit cube, xl=0, xu=1): bounded SBX applied to
    each variable with prob `prob_var`, bounded polynomial mutation. Used only for the bound-handling ablation."""
    n, d = P.shape
    C = P.copy()
    for i in range(0, n - 1, 2):
        if rng.random() > p_c:
            continue
        a, b = P[i], P[i + 1]
        y1, y2 = np.minimum(a, b), np.maximum(a, b)
        diff = y2 - y1
        do = (rng.random(d) < prob_var) & (diff > 1e-14)
        u = rng.random(d)
        safe = np.where(diff > 1e-14, diff, 1.0)
        def betaq(beta):
            alpha = 2.0 - beta ** (-(eta_c + 1))
            return np.where(u <= 1.0 / alpha, (u * alpha) ** (1 / (eta_c + 1)),
                            (1.0 / (2.0 - u * alpha)) ** (1 / (eta_c + 1)))
        c1 = 0.5 * ((y1 + y2) - betaq(1.0 + 2.0 * y1 / safe) * diff)
        c2 = 0.5 * ((y1 + y2) + betaq(1.0 + 2.0 * (1.0 - y2) / safe) * diff)
        c1, c2 = np.clip(c1, 0, 1), np.clip(c2, 0, 1)
        swap = rng.random(d) < 0.5
        o1, o2 = np.where(swap, c2, c1), np.where(swap, c1, c2)
        C[i] = np.where(do, o1, a)
        C[i + 1] = np.where(do, o2, b)
    pm = min(1.0, pm_mult / d)
    mut = rng.random((n, d)) < pm
    u = rng.random((n, d))
    mp = 1.0 / (eta_m + 1)
    xy1, xy2 = 1.0 - C, C
    v1 = 2 * u + (1 - 2 * u) * xy1 ** (eta_m + 1)
    v2 = 2 * (1 - u) + 2 * (u - 0.5) * xy2 ** (eta_m + 1)
    dq = np.where(u < 0.5, v1 ** mp - 1.0, 1.0 - v2 ** mp)
    return np.clip(C + mut * dq, 0, 1)


def nsga2_on_function(f, d, pop, gens, rng, init=None):
    """NSGA-II on a cheap function f(U)->F (used on surrogates)."""
    U = rng.random((pop, d)) if init is None else np.vstack([init, rng.random((max(pop - len(init), 0), d))])[:pop]
    F = f(U)
    keep, rank, cd = survive(F, pop)
    U, F = U[keep], F[keep]
    for _ in range(gens):
        C = sbx_pm(U[tournament(rank, cd, pop, rng)], rng)
        FC = f(C)
        U2, F2 = np.vstack([U, C]), np.vstack([F, FC])
        keep, rank, cd = survive(F2, pop)
        U, F = U2[keep], F2[keep]
    return U, F, rank


# ------------------------------------------------------------- methods
# All methods start from the SAME initial design (evaluator.initial_design),
# spend exactly `budget` true simulations through SimBudget, and never pay
# twice for a design that canonicalises to one already simulated.
def _init(problem, budget, seed, n0):
    ev = SimBudget(problem, budget)
    X0 = initial_design(problem, seed, n0)[:budget]
    return ev, X0, ev.evaluate(X0)


def random_search(problem, budget, seed, n0=None, **kw):
    ev, _, _ = _init(problem, budget, seed, n0)
    rng = np.random.default_rng(seed)
    for _ in range(50 * budget):
        if ev.remaining <= 0:
            break
        ev.evaluate(to_x(problem, rng.random((ev.remaining, problem.n_var))))
    return ev.result()


def nsga2(problem, budget, seed, pop=20, eta_c=15.0, eta_m=20.0, pm_mult=1.0, n0=None, bounded=False, **kw):
    """Numpy NSGA-II. First population = shared initial design (extended by
    random designs if pop > n0, truncated by NSGA-II survival if pop < n0)."""
    rng = np.random.default_rng(seed)
    ev, X0, F0 = _init(problem, budget, seed, n0)
    U, F = to_u(problem, X0), F0
    if len(U) < pop and ev.remaining > 0:
        Ue = to_u(problem, to_x(problem, rng.random((min(pop - len(U), ev.remaining), problem.n_var))))
        F = np.vstack([F, ev.evaluate(to_x(problem, Ue))])
        U = np.vstack([U, Ue])
    keep, rank, cd = survive(F, pop)
    U, F = U[keep], F[keep]
    for _ in range(50 * budget):
        if ev.remaining <= 0:
            break
        n_child = min(pop, ev.remaining)
        op = sbx_pm_bounded if bounded else sbx_pm      # default: unbounded SBX + clip (original pilot behaviour)
        C = op(U[tournament(rank, cd, len(U), rng)], rng, eta_c=eta_c, eta_m=eta_m,
               pm_mult=pm_mult)[:n_child]
        XC = to_x(problem, C)
        FC = ev.evaluate(XC)          # duplicates are answered from cache, not simulated
        C = to_u(problem, XC)
        keep, rank, cd = survive(np.vstack([F, FC]), pop)
        U, F = np.vstack([U, C])[keep], np.vstack([F, FC])[keep]
    return ev.result()


def _normalise_obs(F):
    lo, hi = F.min(0), F.max(0)
    return (F - lo) / np.where(hi - lo > 1e-12, hi - lo, 1.0)


def parego(problem, budget, seed, n0=None, n_cand=3000, rho=0.05, log_transform=False, **kw):
    """GP Bayesian optimisation for 3 objectives via ParEGO (Knowles 2006):
    a random augmented-Tchebycheff weight each step, one GP on the scalar,
    expected improvement maximised over random + local candidates.
    Numpy/sklearn cross-check implementation (rule 4)."""
    rng = np.random.default_rng(seed)
    d = problem.n_var
    ev, X, F = _init(problem, budget, seed, n0)
    gp = GP(d, refit_every=5, seed=seed)
    for _ in range(50 * budget):
        if ev.remaining <= 0:
            break
        U = to_u(problem, np.array(ev.X)); F = np.array(ev.F)
        Fm = _log_cols(F) if log_transform else F
        lam = rng.dirichlet(np.ones(problem.n_obj))
        Fn = _normalise_obs(Fm)
        y = np.max(lam * Fn, 1) + rho * (lam * Fn).sum(1)
        gp.fit(U, y)
        best = y.min()
        top = U[np.argsort(y)[:5]]
        cand = np.vstack([rng.random((n_cand, d)),
                          np.clip(np.repeat(top, 200, 0) + 0.05 * rng.standard_normal((1000, d)), 0, 1)])
        cand = to_u(problem, to_x(problem, cand))
        seen = {u.tobytes() for u in U}
        m, s = gp.predict(cand)
        z = (best - m) / np.maximum(s, 1e-12)
        ei = (best - m) * norm.cdf(z) + s * norm.pdf(z)
        ei[[c.tobytes() in seen for c in cand]] = -np.inf     # never re-propose a simulated design
        ev.evaluate(to_x(problem, cand[np.argmax(ei)]))
    return ev.result({"n_init": len(X)})


def _log_cols(F, cols=(1, 2)):
    F = np.array(F, float)
    F[:, list(cols)] = np.log(np.maximum(F[:, list(cols)], 1e-12))
    return F


def sa_nsga2(problem, budget, seed, n0=None, batch=5, pop=60, gens=40, log_transform=False, **kw):
    """Surrogate-assisted NSGA-II: evolve on per-objective GP means, simulate
    only a spread-out batch of the predicted front each round."""
    rng = np.random.default_rng(seed)
    d = problem.n_var
    ev, X, F = _init(problem, budget, seed, n0)
    lc = (1, 2) if log_transform else ()
    make = lambda: MultiSurrogate(lambda: GP(d, refit_every=3, seed=seed), problem.n_obj, log_cols=lc)  # noqa: E731
    sur = make()
    preds = []
    for _ in range(50 * budget):
        if ev.remaining <= 0:
            break
        U, F = to_u(problem, np.array(ev.X)), np.array(ev.F)
        sur.fit(U, F)
        Uf, Ff, rank = nsga2_on_function(lambda Z: sur.predict(to_u(problem, to_x(problem, Z)))[0],
                                         d, pop, gens, rng, init=U[fast_nondominated_sort(F) == 0])
        front = to_u(problem, to_x(problem, Uf[rank == 0]))
        seen = {u.tobytes() for u in U}
        front = front[[f.tobytes() not in seen for f in front]]
        if len(front) == 0:                      # whole predicted front already simulated
            front = to_u(problem, to_x(problem, rng.random((batch, d))))
        k = min(batch, ev.remaining, len(front))
        chosen = []
        dist = np.min(np.linalg.norm(front[:, None] - U[None], axis=2), 1)
        for _ in range(k):             # greedy max-min spread, away from data
            i = int(np.argmax(dist))
            chosen.append(i)
            dist = np.minimum(dist, np.linalg.norm(front - front[i], axis=1))
            dist[i] = -np.inf
        Un = front[chosen]
        mp, sp = sur.predict(Un)
        Xn = to_x(problem, Un)
        n_before = ev.n_sims
        Fn = ev.evaluate(Xn)
        preds.append(np.hstack([mp, sp, Fn]))
    meta = {"preds": np.vstack(preds) if preds else np.zeros((0, 3 * problem.n_obj)),      # budget <= n0: no surrogate round
            "own_surrogate": lambda U, F: make().fit(U, F)}
    return ev.result(meta)


METHODS = {
    "random": random_search,
    "nsga2": nsga2,
    "gp_bo": parego,
    "sa_nsga2": sa_nsga2,
}
