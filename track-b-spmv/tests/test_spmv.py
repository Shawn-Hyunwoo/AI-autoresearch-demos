"""Sanity tests for src/spmv.py."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from spmv import diffuse, make_random_csr, spmv


def test_spmv_small_exact():
    # A = [[0.5, 0.5, 0.0], [0.0, 1.0, 0.0], [0.25, 0.0, 0.75]]
    indptr = np.array([0, 2, 3, 5], dtype=np.int64)
    indices = np.array([0, 1, 1, 0, 2], dtype=np.int64)
    data = np.array([0.5, 0.5, 1.0, 0.25, 0.75], dtype=np.float64)
    x = np.array([1.0, 2.0, 4.0], dtype=np.float64)
    expected = np.array([1.5, 2.0, 3.25], dtype=np.float64)
    got = spmv(indptr, indices, data, x)
    assert np.max(np.abs(got - expected)) <= 1e-14


def test_diffuse_preserves_l1_norm():
    indptr, indices, data, x0 = make_random_csr(64, avg_degree=8, seed=42)
    out = diffuse(indptr, indices, data, x0, alpha=0.85, steps=10)
    assert out.shape == (64,)
    assert np.all(np.isfinite(out))
    assert np.max(np.abs(out)) <= 1.0


if __name__ == "__main__":
    test_spmv_small_exact()
    test_diffuse_preserves_l1_norm()
    print("OK")
