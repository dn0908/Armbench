import numpy as np
from robot_arm_bench.evaluator import SimBudget, initial_design
from robot_arm_bench.hv import nondominated_mask
from methods.base import to_u, to_x

class HillClimber:
    def __init__(self, sigma=0.1): self.sigma = sigma
    def __call__(self, problem, budget, seed, n0=None, **kw):
        rng = np.random.default_rng(seed)
        ev = SimBudget(problem, budget)
        ev.evaluate(initial_design(problem, seed, n0)[:budget])          # shared start, counted
        while ev.remaining > 0:
            U = to_u(problem, np.array(ev.X)); nd = np.flatnonzero(nondominated_mask(problem.normalise(np.array(ev.F))))
            u = np.clip(U[rng.choice(nd)] + self.sigma * rng.standard_normal(problem.n_var), 0, 1)
            ev.evaluate(to_x(problem, u[None]))
        return ev.result()

METHODS = {"hill_climber": HillClimber()}
