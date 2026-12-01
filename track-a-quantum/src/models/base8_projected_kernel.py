# BASE_8: projected quantum kernel. U(x) = RY(c x_q) + ring CNOT; per-qubit <X>,<Y>,<Z> from 3 global settings
# (all-X, all-Y, all-Z, shots split evenly); outer RBF on the 3n features. c, gamma, reg by 5-fold CV on train.
# Usage: python base8_projected_kernel.py <result_dir> [regime]
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SDG, SEED, H, cnot, gate1, kernel_ridge_cv, load_regime, probs, rbf_options, rho0, ry, sample_freq
from common import save_result, zsign

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
BANDWIDTHS = (0.5, 1.0, 2.0)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
shots_each = None if shots is None else shots // 3
rng = np.random.default_rng(SEED)
zs = zsign(n)
t0 = time.perf_counter()


def features(x, c):
    rho = rho0(len(x), n)
    for q in range(n):
        rho = gate1(rho, ry(c * x[:, q]), q, n, p)
    for q in range(n):
        rho = cnot(rho, q, (q + 1) % n, n, p)
    out = []
    for basis in ("X", "Y", "Z"):
        r = rho
        for q in range(n):
            if basis == "Y":
                r = gate1(r, SDG, q, n, p)
            if basis != "Z":
                r = gate1(r, H, q, n, p)
        out.append(sample_freq(probs(r), shots_each, rng) @ zs)
    return np.concatenate(out, 1)


k_tr_list, k_te_list, opts = [], [], []
for c in BANDWIDTHS:
    k_tr, k_te = rbf_options(features(x_tr, c), features(x_te, c))
    k_tr_list += k_tr
    k_te_list += k_te
    opts += [c] * len(k_tr)
scores, info = kernel_ridge_cv(k_tr_list, k_te_list, y_tr)
info["bandwidth"] = opts[info["option"]]
res = {"n_qubits": n, "depth": 1 + n + 2, "two_qubit_gates": n, "shots": shots if shots is not None else "exact",
       "n_settings": 3, "shots_per_setting": shots_each if shots is not None else "exact", "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res, extra=info)
