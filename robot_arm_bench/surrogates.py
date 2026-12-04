"""Surrogate models with a common fit / predict(mean, std) interface.

GP  : scikit-learn GP, Matern-5/2 ARD + noise. Hyperparameters are
      re-optimised every `refit_every` fits and reused in between, which keeps
      a 200-step BO loop to seconds. Swap for BoTorch SingleTaskGP on a
      machine with torch.
MLPEnsemble : 5 independently initialised MLPs; std = spread of members.
"""
from __future__ import annotations

import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
from sklearn.neural_network import MLPRegressor


class GP:
    def __init__(self, dim: int, refit_every: int = 5, seed: int = 0):
        self.dim = dim
        self.refit_every = refit_every
        self.seed = seed
        self._kernel = None
        self._n_fits = 0
        self.model = None

    def fit(self, X, y):
        y = np.asarray(y, float)
        self._mu, self._sd = y.mean(), y.std() + 1e-12
        yn = (y - self._mu) / self._sd
        optimise = self._kernel is None or self._n_fits % self.refit_every == 0
        if self._kernel is None:
            kernel = (ConstantKernel(1.0, (1e-2, 1e2)) *
                      Matern(np.full(self.dim, 0.3), (1e-2, 1e1), nu=2.5) +
                      WhiteKernel(1e-4, (1e-8, 1e-1)))
        else:
            kernel = self._kernel
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.simplefilter("ignore", UserWarning)
            self.model = GaussianProcessRegressor(
                kernel=kernel, normalize_y=False,
                optimizer="fmin_l_bfgs_b" if optimise else None,
                n_restarts_optimizer=1 if optimise else 0,
                random_state=self.seed).fit(X, yn)
        self._kernel = self.model.kernel_
        self._n_fits += 1
        return self

    def predict(self, X):
        m, s = self.model.predict(np.atleast_2d(X), return_std=True)
        return m * self._sd + self._mu, s * self._sd


class MLPEnsemble:
    def __init__(self, dim: int, n_members: int = 5, seed: int = 0):
        self.members = [MLPRegressor(hidden_layer_sizes=(64, 64), max_iter=3000, alpha=1e-4,
                                     learning_rate_init=3e-3, random_state=seed + k)
                        for k in range(n_members)]

    def fit(self, X, y):
        y = np.asarray(y, float)
        self._mu, self._sd = y.mean(), y.std() + 1e-12
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            for m in self.members:
                m.fit(X, (y - self._mu) / self._sd)
        return self

    def predict(self, X):
        P = np.stack([m.predict(np.atleast_2d(X)) for m in self.members])
        return P.mean(0) * self._sd + self._mu, P.std(0) * self._sd + 1e-9


class MultiSurrogate:
    """One independent surrogate per objective."""

    def __init__(self, factory, n_obj: int, log_cols=()):
        """log_cols: objective indices modelled as log(f) (ablation flag; torque
        and sag are power laws in the widths). predict() maps back to the raw
        scale: mean = exp(m), std = exp(m) * s (delta method)."""
        self.models = [factory() for _ in range(n_obj)]
        self.log_cols = tuple(log_cols)

    def fit(self, X, F):
        for j, m in enumerate(self.models):
            y = F[:, j]
            m.fit(X, np.log(np.maximum(y, 1e-12)) if j in self.log_cols else y)
        return self

    def predict(self, X):
        out = [m.predict(X) for m in self.models]
        mean = [o[0] for o in out]
        std = [o[1] for o in out]
        for j in self.log_cols:
            mean[j], std[j] = np.exp(mean[j]), np.exp(mean[j]) * std[j]
        return np.stack(mean, 1), np.stack(std, 1)
