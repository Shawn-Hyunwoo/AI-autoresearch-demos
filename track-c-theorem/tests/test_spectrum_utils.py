"""Sanity checks for src/spectrum_utils.py."""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from spectrum_utils import logdet_gap, sample_random_spectrum


def test_gap_nonnegative():
    assert abs(logdet_gap(np.array([2.0, 2.0, 2.0]))) <= 1e-15
    eigs = sample_random_spectrum(16, 0.1, 10.0, seed=0)
    assert logdet_gap(eigs) > 0.0


if __name__ == "__main__":
    test_gap_nonnegative()
    print("OK")
