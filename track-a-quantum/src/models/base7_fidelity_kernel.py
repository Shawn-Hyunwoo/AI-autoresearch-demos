# BASE_7: fidelity quantum kernel K(x,x') = P(0..0) of compute-uncompute U(x') ^dag U(x), U(x) = RY(c x_q) + ring CNOT.
# Noisy P0 = Tr[rho(x) E(x')], E(x') = Heisenberg-evolved |0><0| (depolarizing is self-adjoint); each entry sampled with
# `shots` shots. Bandwidth c and ridge reg chosen by 5-fold CV on train. Usage: python base7_fidelity_kernel.py <result_dir> [regime]
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, cnot, depol, kernel_ridge_cv, load_regime, rho0, ry, gate1, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
BANDWIDTHS = (0.5, 1.0, 2.0)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()


def forward(x, c):
    # rho(x): noisy U(x)|0><0|U(x)^dag, depolarizing after each gate
    rho = rho0(len(x), n)
    for q in range(n):
        rho = gate1(rho, ry(c * x[:, q]), q, n, p)
    for q in range(n):
        rho = cnot(rho, q, (q + 1) % n, n, p)
    return rho


def effect(x, c):
    # E(x): adjoint of the noisy U(x)^dag circuit on |0><0| = same gates as U(x), depolarizing applied before each gate
    rho = rho0(len(x), n)
    for q in range(n):
        rho = gate1(depol(rho, [q], p, n), ry(c * x[:, q]), q, n, 0.0)
    for q in range(n):
        rho = cnot(depol(rho, [q, (q + 1) % n], p, n), q, (q + 1) % n, n, 0.0)
    return rho


def sample(k):
    # finite-shot estimate of each probability entry
    return k if shots is None else rng.binomial(int(shots), np.clip(k, 0.0, 1.0)) / int(shots)


k_tr_list, k_te_list = [], []
for c in BANDWIDTHS:
    r_tr, r_te, e_tr = forward(x_tr, c), forward(x_te, c), effect(x_tr, c)
    k_tr = np.real(np.einsum("aij,bji->ab", r_tr, e_tr))
    k_te = np.real(np.einsum("aij,bji->ab", r_te, e_tr))
    # train Gram: one circuit per unordered pair (upper triangle incl. diagonal), mirrored
    k_tr = np.triu(sample(k_tr))
    k_tr_list.append(k_tr + np.triu(k_tr, 1).T)
    k_te_list.append(sample(k_te))
scores, info = kernel_ridge_cv(k_tr_list, k_te_list, y_tr)
info["bandwidth"] = BANDWIDTHS[info["option"]]
n_tr, n_te = len(x_tr), len(x_te)
res = {"n_qubits": n, "depth": 2 * (1 + n), "two_qubit_gates": 2 * n, "shots": shots if shots is not None else "exact",
       "total_circuit_evals": n_tr * (n_tr + 1) // 2 + n_te * n_tr, "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res, extra=info)
