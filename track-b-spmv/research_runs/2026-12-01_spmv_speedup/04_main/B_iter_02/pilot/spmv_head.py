"""Naive CSR sparse matrix-vector multiply and damped graph diffusion."""

from __future__ import annotations

import numpy as np
from scipy.sparse._sparsetools import csr_matvec


def _csr_args(indptr, indices, data):
    # csr_matvec wants matching index dtypes and contiguous float64 data; no copy when already so
    itype = np.result_type(indptr, indices)
    return (np.ascontiguousarray(indptr, dtype=itype), np.ascontiguousarray(indices, dtype=itype),
            np.ascontiguousarray(data, dtype=np.float64))


def spmv(
    indptr: np.ndarray,
    indices: np.ndarray,
    data: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    """Compute y = A @ x for a square CSR matrix A in float64."""
    n = len(indptr) - 1
    ip, ix, d = _csr_args(indptr, indices, data)
    out = np.zeros(n, dtype=np.float64)
    csr_matvec(n, n, ip, ix, d, np.ascontiguousarray(x, dtype=np.float64), out)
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
    x0_arr = np.ascontiguousarray(x0, dtype=np.float64)
    a = float(alpha)
    if steps <= 0 or a == 0.0:
        return x0_arr.copy()
    n = len(indptr) - 1
    ip, ix, d = _csr_args(indptr, indices, data)
    # y = alpha * (c * x0 + A x) with c = (1 - alpha) / alpha: unscaled A, no O(nnz) copy
    c = (1.0 - a) / a
    x = x0_arr.copy()
    y = np.empty(n, dtype=np.float64)
    for _ in range(steps):
        np.multiply(x0_arr, c, out=y)
        csr_matvec(n, n, ip, ix, d, x, y)
        y *= a
        x, y = y, x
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
