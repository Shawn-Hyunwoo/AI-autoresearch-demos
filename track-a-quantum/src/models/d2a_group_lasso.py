# D2_A: group-L1 (L2,1) logistic regression on the Omega_1 harmonic pairs (cos, sin), FISTA + restart, lambda by 5-fold CV.
# Usage: python d2a_group_lasso.py <result_dir> [regime]
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SEED, load_regime, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
N_LAMBDA, FOLDS, ITERS = 8, 5, 500
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
t0 = time.perf_counter()

# features: column 2g = cos(w_g.x), 2g+1 = sin(w_g.x) for each frequency pair g
d = x_tr.shape[1]
omega = np.array([w for w in itertools.product((-1, 0, 1), repeat=d) if any(w) and w[np.flatnonzero(w)[0]] > 0])
f_tr = np.stack([np.cos(x_tr @ omega.T), np.sin(x_tr @ omega.T)], 2).reshape(len(x_tr), -1)
f_te = np.stack([np.cos(x_te @ omega.T), np.sin(x_te @ omega.T)], 2).reshape(len(x_te), -1)
y = y_tr.astype(float)


def fista(f, y, lam):
    # min mean logistic loss + lam * sum_g ||beta_g||_2, bias unpenalized
    n, g = len(y), f.shape[1] // 2
    lip = (np.linalg.norm(f, 2) ** 2 + n) / (4 * n)
    beta, b, zb, z0, t = np.zeros(f.shape[1]), 0.0, np.zeros(f.shape[1]), 0.0, 1.0
    for _ in range(ITERS):
        r = 1 / (1 + np.exp(-(f @ zb + z0))) - y
        nb, n0 = zb - f.T @ r / n / lip, z0 - r.mean() / lip
        blk = nb.reshape(g, 2)
        nrm = np.linalg.norm(blk, axis=1)
        nb = (blk * np.maximum(0, 1 - lam / lip / np.maximum(nrm, 1e-300))[:, None]).ravel()
        if np.dot(zb - nb, nb - beta) + (z0 - n0) * (n0 - b) > 0:
            t = 1.0  # adaptive restart
        tn = (1 + np.sqrt(1 + 4 * t * t)) / 2
        zb, z0 = nb + (t - 1) / tn * (nb - beta), n0 + (t - 1) / tn * (n0 - b)
        beta, b, t = nb, n0, tn
    return beta, b


# lambda grid: log-spaced from lambda_max (all groups zero) down 3 decades; pick by CV accuracy on train
lam_max = np.max(np.linalg.norm((f_tr.T @ (y - y.mean())).reshape(-1, 2), axis=1)) / len(y)
lams = lam_max * np.logspace(0, -3, N_LAMBDA)
fold = np.random.default_rng(SEED).permutation(len(y)) % FOLDS
cv = []
for lam in lams:
    hit = 0
    for k in range(FOLDS):
        beta, b = fista(f_tr[fold != k], y[fold != k], lam)
        hit += np.sum(((f_tr[fold == k] @ beta + b) >= 0) == (y[fold == k] > 0.5))
    cv.append(hit / len(y))
lam = lams[int(np.argmax(cv))]
beta, b = fista(f_tr, y, lam)
active = int(np.sum(np.linalg.norm(beta.reshape(-1, 2), axis=1) > 1e-8))
save_result(RESULT_DIR, REGIME, ids, f_te @ beta + b, "classical", time.perf_counter() - t0,
            extra={"cv_acc": float(max(cv)), "lambda": float(lam), "active_groups": active, "n_groups": len(omega)})
