# D2_C kill_if control: same encoding H, RZ(x_q) with no CNOT; per-qubit X or Y readout over all 2^n settings
# (shots split evenly); every Pauli term in {I,X,Y}^n \ I estimated from the settings that contain it; ridge readout.
# Usage: python d2c_unentangled_xy.py <result_dir> [regime]
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SDG, SEED, H, gate1, kernel_ridge_cv, load_regime, probs, rho0, rz, sample_freq, save_result, zsign

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
REGS = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()

settings = list(itertools.product((0, 1), repeat=n))  # per qubit: 0 = X basis (H), 1 = Y basis (S^dag, H)
shots_each = None if shots is None else shots // len(settings)
zs = zsign(n)
terms = [t for t in itertools.product((0, 1, 2), repeat=n) if any(t)]  # per qubit: 0 = I, 1 = X, 2 = Y


def features(x):
    enc = rho0(len(x), n)
    for q in range(n):
        enc = gate1(enc, H, q, n, p)
        enc = gate1(enc, rz(x[:, q]), q, n, p)
    est = {t: [] for t in terms}
    for st in settings:
        rho = enc
        for q in range(n):
            if st[q]:
                rho = gate1(rho, SDG, q, n, p)
            rho = gate1(rho, H, q, n, p)
        freq = sample_freq(probs(rho), shots_each, rng)
        # this setting contains every term whose non-identity letters match it
        for t in terms:
            if all(a == 0 or a == 1 + s for a, s in zip(t, st)):
                est[t].append(freq @ np.prod(zs[:, [q for q in range(n) if t[q]]], 1))
    return np.stack([np.mean(est[t], 0) for t in terms], 1)


f_tr, f_te = features(x_tr), features(x_te)
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)
res = {"n_qubits": n, "depth": 4, "two_qubit_gates": 0, "shots": shots if shots is not None else "exact",
       "n_settings": len(settings), "shots_per_setting": shots_each if shots is not None else "exact", "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res,
            extra={**info, "n_features": len(terms)})
