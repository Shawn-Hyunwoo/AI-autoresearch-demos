# D1_A kill_if control: same features as d1a_bell_readout.py, but each pair is read in local Z or X basis (no CNOT).
# Per matching, 2^(n/2) settings (Z or X per pair); total shots split evenly over all settings. Ridge readout, reg by CV.
# Usage: python d1a_local_ablation.py <result_dir> [regime]
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, H, gate1, kernel_ridge_cv, load_regime, probs, rho0, ry, sample_freq, save_result, zsign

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
K = n // 2
settings = list(itertools.product((0, 1), repeat=K))  # per pair: 0 = Z basis, 1 = X basis
shots_each = None if shots is None else shots // (len(M) * len(settings))
zs = zsign(n)
subsets = [sub for r in range(1, K + 1) for sub in itertools.combinations(range(K), r)]


def features(x):
    out = []
    for m in M:
        # term[(sub, b)] = estimate of prod_k P_k^(b_k) over pairs in sub, averaged over settings consistent with b
        acc = {}
        for st in settings:
            rho = rho0(len(x), n)
            for q in range(n):
                rho = gate1(rho, ry(x[:, q]), q, n, p)
            for k, (i, j) in enumerate(m):
                if st[k]:
                    rho = gate1(rho, H, i, n, p)
                    rho = gate1(rho, H, j, n, p)
            freq = sample_freq(probs(rho), shots_each, rng)
            par = np.stack([zs[:, i] * zs[:, j] for i, j in m], 1)
            for sub in subsets:
                key = (sub, tuple(st[k] for k in sub))
                acc.setdefault(key, []).append(freq @ np.prod(par[:, list(sub)], 1))
        term = {k: np.mean(v, 0) for k, v in acc.items()}
        # feature for (sub, signs) = prod_k (ZZ_k + s_k XX_k), expanded over basis choices b
        for sub in subsets:
            for signs in itertools.product((1, -1), repeat=len(sub)):
                out.append(sum(np.prod([s for s, bb in zip(signs, b) if bb]) * term[(sub, b)]
                               for b in itertools.product((0, 1), repeat=len(sub))))
    return np.stack(out, 1)


f_tr, f_te = features(x_tr), features(x_te)
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)
res = {"n_qubits": n, "depth": 2, "two_qubit_gates": 0, "shots": shots if shots is not None else "exact",
       "n_settings": len(M) * len(settings), "shots_per_setting": shots_each if shots is not None else "exact",
       "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, scores, "quantum", time.perf_counter() - t0, res,
            extra={**info, "n_features": f_tr.shape[1]})
