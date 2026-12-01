"""Utilities for evaluating log-determinant Jensen gaps on SPD spectra."""

from __future__ import annotations

import numpy as np


def logdet_gap(eigs: np.ndarray) -> float:
    """Compute log(mean(eigs)) - mean(log(eigs)) >= 0 for positive eigenvalues."""
    lam = np.asarray(eigs, dtype=np.float64)
    if lam.ndim != 1 or lam.size == 0 or np.any(lam <= 0.0):
        raise ValueError("Eigenvalues must be a non-empty 1D array of positive floats.")
    mu = float(np.mean(lam))
    return float(np.log(mu) - np.mean(np.log(lam)))


def sample_random_spectrum(n: int, m: float, M: float, seed: int = 0) -> np.ndarray:
    """Sample n eigenvalues in [m, M] with endpoints included when n >= 2."""
    rng = np.random.default_rng(seed)
    if n == 1:
        return np.array([0.5 * (m + M)], dtype=np.float64)
    inner = rng.uniform(m, M, size=n - 2)
    return np.concatenate(([m, M], inner)).astype(np.float64)
