# BASE_5: repo's naive 1-layer VQC (RY(x), ring CNOT, RY(w), measure Z), readout a*<Z_0>+b, gate-level noise + shots.
# Usage: python base5_naive_vqc.py <result_dir> [regime] [maxiter]
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, cnot, gate1, load_regime, probs, rho0, ry, sample_freq, save_result, zsign

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
MAXITER = int(sys.argv[3]) if len(sys.argv) > 3 else 100
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()


def circuit_probs(x, w):
    rho = rho0(len(x), n)
    for q in range(n):
        rho = gate1(rho, ry(x[:, q]), q, n, p)
    for q in range(n):
        rho = cnot(rho, q, (q + 1) % n, n, p)
    for q in range(n):
        rho = gate1(rho, ry(w[q]), q, n, p)
    return probs(rho)


# training: logistic loss on exact noisy <Z_0> (ponytail: no shot noise during training; parameter-shift with shots if needed)
ys = 2.0 * y_tr - 1.0
zs = zsign(n)


def loss(par):
    z0 = circuit_probs(x_tr, par[:n]) @ zs[:, 0]
    return np.mean(np.logaddexp(0.0, -ys * (par[n] * z0 + par[n + 1])))


par0 = np.concatenate([rng.uniform(0, 2 * np.pi, n), [1.0, 0.0]])
opt = minimize(loss, par0, method="L-BFGS-B", options={"maxiter": MAXITER})

# inference: test <Z_0> estimated from `shots` Z-basis shots
z0_te = sample_freq(circuit_probs(x_te, opt.x[:n]), shots, rng) @ zs[:, 0]
res = {"n_qubits": n, "depth": n + 2, "two_qubit_gates": n, "shots": shots if shots is not None else "exact",
       "n_settings": 1, "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, opt.x[n] * z0_te + opt.x[n + 1], "quantum", time.perf_counter() - t0, res,
            extra={"train_loss": float(opt.fun), "n_iter": int(opt.nit)})
