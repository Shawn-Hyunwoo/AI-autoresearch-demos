"""Baseline plain Monte Carlo numerical integrator on [0, 1]^d."""

from __future__ import annotations

from typing import Callable
import numpy as np


def plain_mc_integrate(
    fn: Callable[[np.ndarray], np.ndarray],
    dim: int,
    n_samples: int,
    seed: int = 0,
) -> float:
    """Estimate E[fn(U)] for U ~ Uniform([0, 1]^dim) using plain i.i.d. samples."""
    rng = np.random.default_rng(seed)
    u = rng.random((n_samples, dim), dtype=np.float64)
    vals = np.asarray(fn(u), dtype=np.float64)
    return float(np.mean(vals))


def smooth_product(u: np.ndarray) -> np.ndarray:
    """Monotone smooth integrand: prod_j exp(u_j / d). Exact integral = ((exp(1/d)-1)*d)^d."""
    d = u.shape[1]
    return np.exp(np.mean(u, axis=1))


def exact_smooth_product(dim: int) -> float:
    return float(((np.exp(1.0 / dim) - 1.0) * dim) ** dim)


def oscillatory_sum(u: np.ndarray) -> np.ndarray:
    """Non-monotone oscillatory integrand: mean_j cos(2*pi*u_j) + 0.5*u_j^2. Exact = 1/6."""
    return np.mean(np.cos(2.0 * np.pi * u) + 0.5 * (u ** 2), axis=1)


def exact_oscillatory_sum() -> float:
    return 1.0 / 6.0
