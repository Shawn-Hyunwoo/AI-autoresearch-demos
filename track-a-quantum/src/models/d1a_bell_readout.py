# D1_A: RY(x) encoding, Bell-basis readout of disjoint qubit pairs over all perfect matchings, ridge on shot-averaged
# subset products of u=ZZ+XX (=cos(xi-xj)) and v=ZZ-XX (=cos(xi+xj)). Shots split evenly across matchings.
# Usage: python d1a_bell_readout.py <result_dir> [regime]
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, H, cnot, gate1, kernel_ridge_cv, load_regime, probs, rho0, ry, sample_freq, save_result, zsign

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
REGS = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()


def matchings(qs):
    # all perfect matchings of the qubit list (3 for n=4, 15 for n=6)
    if not qs:
        return [[]]
    return [[(qs[0], qs[k])] + m for k in range(1, len(qs)) for m in matchings(qs[1:k] + qs[k + 1:])]


M = matchings(list(range(n)))
shots_each = None if shots is None else shots // len(M)
zs = zsign(n)
# per-matching feature table over 2^n outcomes: for each non-empty pair subset and u/v choice, product of single-shot values
choices = [c for r in range(1, n // 2 + 1) for sub in itertools.combinations(range(n // 2), r)
           for c in itertools.product(*[[(k, 1), (k, -1)] for k in sub])]


def features(x):
    out = []
    for m in M:
        rho = rho0(len(x), n)
        for q in range(n):
            rho = gate1(rho, ry(x[:, q]), q, n, p)
        for i, j in m:
            rho = cnot(rho, i, j, n, p)
            rho = gate1(rho, H, i, n, p)
        freq = sample_freq(probs(rho), shots_each, rng)
        # after CNOT(i->j), H(i): ZZ = Z_j, XX = Z_i on the outcome bits
        zz = np.stack([zs[:, j] for i, j in m], 1)
        xx = np.stack([zs[:, i] for i, j in m], 1)
        table = np.stack([np.prod([zz[:, k] + s * xx[:, k] for k, s in c], 0) for c in choices], 1)
        out.append(freq @ table)
    return np.concatenate(out, 1)


# train and test features both estimated with the regime's shots and noise; linear ridge with intercept, reg by CV
f_tr, f_te = features(x_tr), features(x_te)
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)
res = {"n_qubits": n, "depth": 3, "two_qubit_gates": n // 2, "shots": shots if shots is not None else "exact",
       "n_settings": len(M), "shots_per_setting": shots_each if shots is not None else "exact",
       "two_qubit_gates_total_over_settings": n // 2 * len(M), "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res,
            extra={**info, "n_features": f_tr.shape[1]})
