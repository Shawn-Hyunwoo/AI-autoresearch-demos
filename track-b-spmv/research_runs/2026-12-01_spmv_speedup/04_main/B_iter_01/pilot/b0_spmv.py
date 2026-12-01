"""Naive CSR sparse matrix-vector multiply and damped graph diffusion."""

from __future__ import annotations

import numpy as np


def spmv(
    indptr: np.ndarray,
    indices: np.ndarray,
    data: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    """Compute y = A @ x for a square CSR matrix A in float64."""
    n = len(indptr) - 1
    out = np.zeros(n, dtype=np.float64)
    for row in range(n):
        start = int(indptr[row])
        end = int(indptr[row + 1])
        acc = 0.0
        for idx in range(start, end):
            col = int(indices[idx])
            acc += float(data[idx]) * float(x[col])
        out[row] = acc
    return out


def diffuse(
    indptr: np.ndarray,
    indices: np.ndarray,
    data: np.ndarray,
    x0: np.ndarray,
    alpha: float = 0.85,
    steps: int = 10,
) -> np.ndarray:
    """Run `steps` iterations of x_{t+1} = (1 - alpha) * x0 + alpha * (A @ x_t)."""
    x0_arr = np.asarray(x0, dtype=np.float64)
    x = x0_arr.copy()
    one_minus_alpha = 1.0 - float(alpha)
    a = float(alpha)
    for _ in range(steps):
        ax = spmv(indptr, indices, data, x)
        nxt = np.empty_like(x)
        for i in range(len(x)):
            nxt[i] = one_minus_alpha * float(x0_arr[i]) + a * float(ax[i])
        x = nxt
    return x


def make_random_csr(n: int, avg_degree: int = 12, seed: int = 0):
    """Build a deterministic row-stochastic CSR matrix and initial vector x0."""
    rng = np.random.default_rng(seed)
    degrees = rng.integers(max(1, avg_degree // 2), avg_degree + avg_degree // 2 + 1, size=n)
    indptr = np.empty(n + 1, dtype=np.int64)
    indptr[0] = 0
    np.cumsum(degrees, out=indptr[1:])
    nnz = int(indptr[-1])
    indices = rng.integers(0, n, size=nnz, dtype=np.int64)
    raw = rng.random(nnz, dtype=np.float64) + 0.1
    data = np.empty(nnz, dtype=np.float64)
    for row in range(n):
        s, e = int(indptr[row]), int(indptr[row + 1])
        row_sum = float(np.sum(raw[s:e]))
        data[s:e] = raw[s:e] / row_sum
    x0 = rng.random(n, dtype=np.float64)
    x0 /= np.sum(x0)
    return indptr, indices, data, x0
