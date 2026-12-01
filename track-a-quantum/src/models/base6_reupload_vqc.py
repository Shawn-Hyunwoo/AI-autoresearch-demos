# BASE_6: L-layer data re-uploading VQC [RY(x); RZ(t),RY(t); ring CNOT] x L, readout w.<Z> + b, gate-level noise + shots.
# Usage: python base6_reupload_vqc.py <result_dir> [regime] [maxiter]
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, cnot, gate1, load_regime, probs, rho0, ry, rz, sample_freq, save_result, zsign

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
MAXITER = int(sys.argv[3]) if len(sys.argv) > 3 else 60
L = 2
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n, shots, p = cfg["n_qubits"], cfg["shots"], cfg["depol_p"]
rng = np.random.default_rng(SEED)
t0 = time.perf_counter()


def circuit_probs(x, th):
    rho = rho0(len(x), n)
    for l in range(L):
        for q in range(n):
            rho = gate1(rho, ry(x[:, q]), q, n, p)
        for q in range(n):
            rho = gate1(rho, rz(th[l, q, 0]), q, n, p)
            rho = gate1(rho, ry(th[l, q, 1]), q, n, p)
        for q in range(n):
            rho = cnot(rho, q, (q + 1) % n, n, p)
    return probs(rho)


# training: logistic loss on exact noisy <Z_q> (ponytail: no shot noise during training; parameter-shift with shots if needed)
ys = 2.0 * y_tr - 1.0
zs = zsign(n)
n_th = L * n * 2


def loss(par):
    z = circuit_probs(x_tr, par[:n_th].reshape(L, n, 2)) @ zs
    return np.mean(np.logaddexp(0.0, -ys * (z @ par[n_th:n_th + n] + par[-1]))) + 1e-3 * np.sum(par[n_th:] ** 2)


par0 = np.concatenate([rng.uniform(0, 2 * np.pi, n_th), rng.normal(0, 0.1, n), [0.0]])
opt = minimize(loss, par0, method="L-BFGS-B", options={"maxiter": MAXITER})

# inference: test <Z_q> estimated from `shots` Z-basis shots
z_te = sample_freq(circuit_probs(x_te, opt.x[:n_th].reshape(L, n, 2)), shots, rng) @ zs
res = {"n_qubits": n, "depth": L * (3 + n), "two_qubit_gates": L * n, "shots": shots if shots is not None else "exact",
       "n_settings": 1, "layers": L, "depol_p": p}
save_result(RESULT_DIR, REGIME, ids, z_te @ opt.x[n_th:n_th + n] + opt.x[-1], "quantum", time.perf_counter() - t0, res,
            extra={"train_loss": float(opt.fun), "n_iter": int(opt.nit)})
