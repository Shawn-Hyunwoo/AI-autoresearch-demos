# Shared pieces for src/models/*: regime inputs, result files, ridge CV, noisy density-matrix gates, shot sampling.
import json
import os
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
INPUTS = REPO / "research_runs" / "2026-12-01_noisy_vqc" / "evaluation" / "inputs"
SEED = int(os.environ.get("AR_SEED", "0"))


def load_regime(regime):
    d = np.load(INPUTS / regime / "data.npz")
    cfg = json.loads((INPUTS / regime / "config.json").read_text())
    return d["x_train"], d["y_train"], d["x_test"], [str(i) for i in d["test_ids"]], cfg


def save_result(result_dir, regime, ids, scores, kind, wall, resources=None, extra=None):
    # label = 1 where score >= 0; scores are real-valued margins
    out = Path(result_dir)
    out.mkdir(parents=True, exist_ok=True)
    scores = np.asarray(scores, dtype=float)
    pred = {"regime": regime, "model_kind": kind, "seed": SEED, "wall_time_sec": wall, "ids": ids,
            "labels": [int(s >= 0.0) for s in scores], "scores": [float(s) for s in scores], "extra": extra or {}}
    (out / "predictions.json").write_text(json.dumps(pred))
    if resources is not None:
        (out / "resources.json").write_text(json.dumps(resources, indent=1))


def kernel_ridge_cv(k_tr_list, k_te_list, y, regs=(1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0), folds=5):
    # pick (kernel option, reg) by 5-fold CV accuracy on train only, refit on all train, return test margins
    ys = 2.0 * y - 1.0
    fold = np.random.default_rng(SEED).permutation(len(y)) % folds
    best = (-1.0, 0, regs[0])
    for a, k in enumerate(k_tr_list):
        for reg in regs:
            hit = 0
            for f in range(folds):
                tr, va = fold != f, fold == f
                alpha = np.linalg.solve(k[np.ix_(tr, tr)] + reg * np.eye(tr.sum()), ys[tr])
                hit += np.sum((k[np.ix_(va, tr)] @ alpha >= 0.0) == (ys[va] > 0))
            if hit / len(y) > best[0]:
                best = (hit / len(y), a, reg)
    cv_acc, a, reg = best
    alpha = np.linalg.solve(k_tr_list[a] + reg * np.eye(len(y)), ys)
    return k_te_list[a] @ alpha, {"cv_acc": float(cv_acc), "option": int(a), "reg": float(reg)}


def rbf_options(f_tr, f_te, mults=(0.3, 1.0, 3.0, 10.0, 30.0, 100.0)):
    # RBF Gram matrices with gamma = mult / median squared train distance
    d_tr = np.sum((f_tr[:, None] - f_tr[None]) ** 2, -1)
    d_te = np.sum((f_te[:, None] - f_tr[None]) ** 2, -1)
    g0 = 1.0 / np.median(d_tr[d_tr > 0])
    return [np.exp(-m * g0 * d_tr) for m in mults], [np.exp(-m * g0 * d_te) for m in mults]


# ---- noisy density-matrix simulator, batched over inputs; qubit 0 is the most significant bit ----
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
SDG = np.diag([1, -1j])


def ry(theta):
    c, s = np.cos(np.asarray(theta) / 2), np.sin(np.asarray(theta) / 2)
    return np.stack([np.stack([c, -s], -1), np.stack([s, c], -1)], -2).astype(complex)


def rz(theta):
    e = np.exp(-0.5j * np.asarray(theta))
    z = np.zeros_like(e)
    return np.stack([np.stack([e, z], -1), np.stack([z, e.conj()], -1)], -2)


def rho0(batch, n):
    r = np.zeros((batch, 1 << n, 1 << n), dtype=complex)
    r[:, 0, 0] = 1.0
    return r


def depol(rho, qs, p, n):
    # rho -> (1-p) rho + p * I/2^k (x) Tr_qs(rho)
    if p == 0.0:
        return rho
    b, k = rho.shape[0], len(qs)
    src = [1 + q for q in qs] + [1 + n + q for q in qs]
    dst = list(range(2 * n + 1 - 2 * k, 2 * n + 1))
    t = np.moveaxis(rho.reshape((b,) + (2,) * (2 * n)), src, dst)
    shp = t.shape
    t = t.reshape(shp[:-2 * k] + (1 << k, 1 << k))
    red = np.trace(t, axis1=-2, axis2=-1)
    t = (1 - p) * t + p * red[..., None, None] * np.eye(1 << k) / (1 << k)
    return np.moveaxis(t.reshape(shp), dst, src).reshape(rho.shape)


def gate1(rho, u, q, n, p):
    # rho -> U rho U^dag on qubit q (u: (2,2) or per-input (B,2,2)), then 1q depolarizing
    b, d = rho.shape[0], 1 << n
    u = np.broadcast_to(u, (b, 2, 2))
    a, c = 1 << q, 1 << (n - q - 1)
    r = np.einsum("bij,bajcd->baicd", u, rho.reshape(b, a, 2, c, d)).reshape(b, d, d)
    r = np.einsum("bij,bdajc->bdaic", u.conj(), r.reshape(b, d, a, 2, c)).reshape(b, d, d)
    return depol(r, [q], p, n)


def cnot(rho, ctrl, targ, n, p):
    # permutation conjugation, then 2q depolarizing on (ctrl, targ)
    idx = np.arange(1 << n)
    perm = np.where((idx >> (n - 1 - ctrl)) & 1, idx ^ (1 << (n - 1 - targ)), idx)
    return depol(rho[:, perm][:, :, perm], [ctrl, targ], p, n)


def probs(rho):
    pr = np.clip(np.real(np.diagonal(rho, axis1=1, axis2=2)), 0.0, None)
    return pr / pr.sum(1, keepdims=True)


def sample_freq(pr, shots, rng):
    # finite-shot outcome frequencies (B, 2^n); shots=None returns exact probabilities
    if shots is None:
        return pr
    return rng.multinomial(int(shots), pr) / int(shots)


def zsign(n):
    # (2^n, n) matrix of (-1)^bit_q, so freq @ zsign(n) = <Z_q>
    idx = np.arange(1 << n)
    return np.stack([1.0 - 2.0 * ((idx >> (n - 1 - q)) & 1) for q in range(n)], 1)
