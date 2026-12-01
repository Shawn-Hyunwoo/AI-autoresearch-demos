# D2_C without prior pair knowledge: the D2_C circuit (H, RZ(x_q), CNOT on a pairing, RY(pi/2) on controls) run once per
# perfect matching (3 for n=4, 15 for n=6), shots split evenly; Walsh-Hadamard parities of every matching concatenated.
# Usage: python d2c_all_matchings.py <result_dir> [regime] [twin]
#   twin: classical control, same features computed exactly (no shots, no noise)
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
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()


def matchings(qs):
    # all perfect matchings of the qubit list (3 for n=4, 15 for n=6)
    if not qs:
        return [[]]
    return [[(qs[0], qs[k])] + m for k in range(1, len(qs)) for m in matchings(qs[1:k] + qs[k + 1:])]


M = matchings(list(range(n)))
shots_each = None if shots is None else shots // len(M)
W = hadamard(1 << n)[:, 1:]  # freq @ W = all 2^n-1 Z-parities


def features(x, p, shots_each):
    out = []
    for m in M:
        rho = rho0(len(x), n)
        for q in range(n):
            rho = gate1(rho, H, q, n, p)
            rho = gate1(rho, rz(x[:, q]), q, n, p)
        for i, j in m:
            rho = cnot(rho, i, j, n, p)
        for i, j in m:
            rho = gate1(rho, ry(np.pi / 2), i, n, p)
        out.append(sample_freq(probs(rho), shots_each, rng) @ W)
    return np.concatenate(out, 1)


f_tr, f_te = features(x_tr, p, shots_each), features(x_te, p, shots_each)
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)

# diagnostic only (not used for prediction): R^2 of the generator's noiseless signal on exact noiseless train features
sig = np.cos(x_tr[:, 0] - x_tr[:, 1]) * np.cos(x_tr[:, 2] - x_tr[:, 3])
if n >= 6:
    sig = sig + 0.5 * np.cos(x_tr[:, 4] - x_tr[:, 5])
a = np.concatenate([features(x_tr, 0.0, None), np.ones((len(x_tr), 1))], 1)
r2 = 1.0 - np.sum((sig - a @ np.linalg.lstsq(a, sig, rcond=None)[0]) ** 2) / np.sum((sig - sig.mean()) ** 2)
extra = {**info, "n_features": f_tr.shape[1], "n_matchings": len(M), "exact_target_r2": float(r2)}

if TWIN:
    save_result(RESULT_DIR, REGIME, ids, scores, "classical", time.perf_counter() - t0, extra=extra)
else:
    res = {"n_qubits": n, "depth": 4, "two_qubit_gates": n // 2, "shots": shots if shots is not None else "exact",
           "n_settings": len(M), "shots_per_setting": shots_each if shots is not None else "exact",
           "two_qubit_gates_total_over_settings": n // 2 * len(M), "depol_p": p}
    save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res, extra=extra)
