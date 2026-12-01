"""Naive CSR sparse matrix-vector multiply and damped graph diffusion."""

from __future__ import annotations

import os
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.sparse._sparsetools import csr_matvec

_PAR_MIN_NNZ = 50_000  # below this, thread handoff costs more than the matvec
_PAR_THREADS = 4
# persistent workers: starting threads costs ~0.15 ms per call; the lock serializes callers so pool tasks never queue
_POOL = ThreadPoolExecutor(_PAR_THREADS - 1)
_POOL_LOCK = threading.Lock()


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
    bufs = [x0_arr.copy(), np.empty(n, dtype=np.float64)]
    # rows split into P nnz-balanced blocks; csr_matvec releases the GIL, so blocks run in parallel
    P = 1 if ip[-1] < _PAR_MIN_NNZ else min(_PAR_THREADS, os.cpu_count() or 1)
    cuts = np.searchsorted(ip, np.linspace(0, ip[-1], P + 1)).tolist()
    cuts[0], cuts[-1] = 0, n

    def step(k, t):
        r0, r1 = cuts[k], cuts[k + 1]
        yk = bufs[(t + 1) % 2][r0:r1]
        np.multiply(x0_arr[r0:r1], c, out=yk)
        csr_matvec(r1 - r0, n, ip[r0:r1 + 1], ix, d, bufs[t % 2], yk)
        yk *= a

    # main thread runs block 0 and hands each step to workers with go/done locks (cheaper than a Barrier)
    go = [threading.Lock() for _ in range(P)]
    done = [threading.Lock() for _ in range(P)]
    for lock in go + done:
        lock.acquire()

    def work(k):
        for t in range(steps):
            go[k].acquire()
            step(k, t)
            done[k].release()

    with _POOL_LOCK:
        workers = [_POOL.submit(work, k) for k in range(1, P)]
        for t in range(steps):
            for k in range(1, P):
                go[k].release()
            step(0, t)
            for k in range(1, P):
                done[k].acquire()
        for w in workers:
            w.result()
    return bufs[steps % 2]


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
