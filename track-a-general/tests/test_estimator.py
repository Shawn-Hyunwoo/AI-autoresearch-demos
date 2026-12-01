"""Sanity tests for src/estimator.py."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from estimator import (
    exact_oscillatory_sum,
    exact_smooth_product,
    oscillatory_sum,
    plain_mc_integrate,
    smooth_product,
)


def test_plain_mc_reasonable():
    est = plain_mc_integrate(smooth_product, dim=4, n_samples=20000, seed=0)
    truth = exact_smooth_product(4)
    assert abs(est - truth) < 0.02

    est2 = plain_mc_integrate(oscillatory_sum, dim=16, n_samples=20000, seed=1)
    assert abs(est2 - exact_oscillatory_sum()) < 0.02


if __name__ == "__main__":
    test_plain_mc_reasonable()
    print("OK")
