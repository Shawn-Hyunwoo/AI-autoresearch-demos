# D2_C: H, RZ(x_q), CNOT(2k->2k+1), RY(pi/2) on control qubits; one Z-basis shot batch per input; Walsh-Hadamard
# transform of the histogram gives all 2^n-1 Z-parities; ridge readout, reg by CV.
# Usage: python d2c_fwht_parity.py <result_dir> [regime] [twin]
#   twin: classical control with the same pairing prior, same features computed exactly (no shots, no noise)
import sys
import time
from pathlib import Path

import numpy as np
from scipy.linalg import hadamard

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, H, cnot, gate1, kernel_ridge_cv, load_regime, probs, rho0, ry, rz, sample_freq, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
TWIN = len(sys.argv) > 3 and sys.argv[3] == "twin"
REGS = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
if TWIN:
    shots, p = None, 0.0
# ponytail: fixed layout; nearest-neighbour pairs (2k, 2k+1) coincide with the generator's interacting pairs (prior knowledge)
THETA = [np.pi / 2 if q % 2 == 0 else 0.0 for q in range(n)]
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()


def circuit_probs(x, p):
    rho = rho0(len(x), n)
    for q in range(n):
        rho = gate1(rho, H, q, n, p)
        rho = gate1(rho, rz(x[:, q]), q, n, p)
    for q in range(0, n - 1, 2):
        rho = cnot(rho, q, q + 1, n, p)
    for q in range(n):
        if THETA[q]:
            rho = gate1(rho, ry(THETA[q]), q, n, p)
    return probs(rho)


# FWHT: hadamard(2^n)[b, S] = (-1)^{popcount(b & S)}, so freq @ W = <Z_S>; drop S = 0 (constant)
W = hadamard(1 << n)[:, 1:]
f_tr = sample_freq(circuit_probs(x_tr, p), shots, rng) @ W
f_te = sample_freq(circuit_probs(x_te, p), shots, rng) @ W
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)

# diagnostic only (not used for prediction): R^2 of the generator's noiseless signal on exact noiseless train features
sig = np.cos(x_tr[:, 0] - x_tr[:, 1]) * np.cos(x_tr[:, 2] - x_tr[:, 3])
if n >= 6:
    sig = sig + 0.5 * np.cos(x_tr[:, 4] - x_tr[:, 5])
a = np.concatenate([circuit_probs(x_tr, 0.0) @ W, np.ones((len(x_tr), 1))], 1)
r2 = 1.0 - np.sum((sig - a @ np.linalg.lstsq(a, sig, rcond=None)[0]) ** 2) / np.sum((sig - sig.mean()) ** 2)

extra = {**info, "n_features": W.shape[1], "exact_target_r2": float(r2)}
if TWIN:
    save_result(RESULT_DIR, REGIME, ids, scores, "classical", time.perf_counter() - t0, extra=extra)
    sys.exit(0)
res = {"n_qubits": n, "depth": 4, "two_qubit_gates": n // 2, "shots": shots if shots is not None else "exact",
       "n_settings": 1, "total_circuit_evals": len(x_tr) + len(x_te), "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res, extra=extra)
