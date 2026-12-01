"""Sanity tests for src/vqc_baseline.py."""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vqc_baseline import (
    classical_rbf_ridge_predict,
    make_parity_dataset,
    naive_vqc_predict_proba,
    naive_vqc_resources,
)


def test_baselines_run():
    x_tr, y_tr = make_parity_dataset(80, n_features=4, seed=0)
    x_te, y_te = make_parity_dataset(40, n_features=4, seed=1)

    probs = naive_vqc_predict_proba(x_te, np.zeros(4), shots=256, depol_p=0.01, seed=0)
    assert probs.shape == (40,) and np.all((probs >= 0.0) & (probs <= 1.0))

    res = naive_vqc_resources(4, shots=256)
    assert res["n_qubits"] == 4 and res["two_qubit_gates"] == 4

    preds = classical_rbf_ridge_predict(x_tr, y_tr, x_te)
    acc = float(np.mean(preds == y_te))
    assert 0.0 <= acc <= 1.0


if __name__ == "__main__":
    test_baselines_run()
    print("OK")
