"""Small CPU baseline: naive 1-layer VQC and classical RBF kernel classifier."""

from __future__ import annotations

import numpy as np


def make_parity_dataset(
    n_samples: int,
    n_features: int = 4,
    noise_flip: float = 0.05,
    seed: int = 0,
):
    """Periodic multi-feature parity task on [0, 2*pi)^n_features (labels in {0, 1})."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(0.0, 2.0 * np.pi, size=(n_samples, n_features))
    # Pairwise phase correlation target (non-linearly separable in raw coordinates)
    signal = np.cos(x[:, 0] - x[:, 1]) * np.cos(x[:, 2] - x[:, 3])
    if n_features >= 6:
        signal = signal + 0.5 * np.cos(x[:, 4] - x[:, 5])
    y = (signal >= 0.0).astype(np.int64)
    if noise_flip > 0.0:
        flips = rng.random(n_samples) < noise_flip
        y = np.where(flips, 1 - y, y)
    return x.astype(np.float64), y


def _apply_ry(state: np.ndarray, qubit: int, theta: float, n_qubits: int) -> np.ndarray:
    c = np.cos(0.5 * theta)
    s = np.sin(0.5 * theta)
    st = state.reshape([2] * n_qubits)
    st = np.moveaxis(st, qubit, 0)
    out = np.empty_like(st)
    out[0] = c * st[0] - s * st[1]
    out[1] = s * st[0] + c * st[1]
    return np.moveaxis(out, 0, qubit).reshape(-1)


def _apply_cnot(state: np.ndarray, ctrl: int, targ: int, n_qubits: int) -> np.ndarray:
    st = state.reshape([2] * n_qubits)
    st = np.moveaxis(st, [ctrl, targ], [0, 1])
    out = st.copy()
    out[1, 0] = st[1, 1]
    out[1, 1] = st[1, 0]
    return np.moveaxis(out, [0, 1], [ctrl, targ]).reshape(-1)


def naive_vqc_predict_proba(
    x: np.ndarray,
    weights: np.ndarray,
    shots: int | None = None,
    depol_p: float = 0.0,
    seed: int = 0,
) -> np.ndarray:
    """Naive 1-layer RY encoding + ring CNOT + RY variational layer, measuring Z_0."""
    rng = np.random.default_rng(seed)
    n_samples, n_qubits = x.shape
    dim = 1 << n_qubits
    probs = np.empty(n_samples, dtype=np.float64)
    for i in range(n_samples):
        st = np.zeros(dim, dtype=np.complex128)
        st[0] = 1.0
        for q in range(n_qubits):
            st = _apply_ry(st, q, float(x[i, q]), n_qubits)
        for q in range(n_qubits):
            st = _apply_cnot(st, q, (q + 1) % n_qubits, n_qubits)
        for q in range(n_qubits):
            st = _apply_ry(st, q, float(weights[q]), n_qubits)
        # Probability of qubit 0 being |0>
        p0 = float(np.sum(np.abs(st[: dim // 2]) ** 2))
        if depol_p > 0.0:
            # Global effective damping approximation for baseline logging
            damp = (1.0 - depol_p) ** n_qubits
            p0 = 0.5 + damp * (p0 - 0.5)
        if shots is not None:
            p0 = float(rng.binomial(shots, np.clip(p0, 0.0, 1.0)) / shots)
        probs[i] = p0
    return probs


def naive_vqc_resources(n_qubits: int, shots: int | None = None) -> dict:
    return {
        "n_qubits": int(n_qubits),
        "depth": 2 + int(n_qubits),
        "two_qubit_gates": int(n_qubits),
        "shots": int(shots) if shots is not None else "exact",
    }


def classical_rbf_ridge_predict(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    gamma: float = 0.5,
    reg: float = 1e-2,
) -> np.ndarray:
    """Simple classical RBF kernel ridge baseline (pure NumPy, no sklearn required)."""
    y_signed = 2.0 * y_train.astype(np.float64) - 1.0
    d_tr = np.sum((x_train[:, None, :] - x_train[None, :, :]) ** 2, axis=-1)
    k_tr = np.exp(-gamma * d_tr)
    alpha = np.linalg.solve(k_tr + reg * np.eye(len(x_train)), y_signed)
    d_te = np.sum((x_test[:, None, :] - x_train[None, :, :]) ** 2, axis=-1)
    k_te = np.exp(-gamma * d_te)
    scores = k_te @ alpha
    return (scores >= 0.0).astype(np.int64)
