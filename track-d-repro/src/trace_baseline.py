"""Minimal starting helper for stochastic trace estimation experiments."""

from __future__ import annotations

import numpy as np


def power_law_eigenvalues(dim: int, c: float) -> np.ndarray:
    """Return diagonal spectrum Lambda_ii = i^{-c} for i = 1..dim."""
    idx = np.arange(1, dim + 1, dtype=np.float64)
    return idx ** (-float(c))


def hutchinson_trace(matvec, dim: int, queries: int, seed: int = 0) -> float:
    """Standard Hutchinson trace estimator with Rademacher probes."""
    rng = np.random.default_rng(seed)
    probes = rng.choice([-1.0, 1.0], size=(dim, queries))
    av = matvec(probes)
    return float(np.mean(np.sum(probes * av, axis=0)))
