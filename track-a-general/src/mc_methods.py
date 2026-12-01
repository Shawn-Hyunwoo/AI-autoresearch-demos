"""Integral estimators on [0,1]^d. Each takes (f, d, n, rng) and calls f on at most n points in total."""

import warnings

import numpy as np
from scipy.stats import qmc

from estimator import plain_mc_integrate


def sobol_points(d, n, rng):
    # scrambled Sobol', first point kept; random_base2 when n is a power of two, else plain random(n)
    eng = qmc.Sobol(d, scramble=True, seed=rng)
    if n & (n - 1) == 0:
        return eng.random_base2(int(np.log2(n)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return eng.random(n)


# BASE_1: plain i.i.d. MC (repo baseline)
def plain(f, d, n, rng):
    return plain_mc_integrate(f, d, n, seed=int(rng.integers(2**63)))


# BASE_2: single scrambled Sobol' net of n points
def sobol(f, d, n, rng):
    return float(np.mean(f(sobol_points(d, n, rng))))


# BASE_3: global antithetic pairs (u, 1-u); n//2 pairs
def antithetic(f, d, n, rng):
    u = rng.random((n // 2, d))
    return float(np.mean(f(np.vstack([u, 1.0 - u]))))


# BASE_4: Latin hypercube sampling
def lhs(f, d, n, rng):
    return float(np.mean(f(qmc.LatinHypercube(d, seed=rng).random(n))))


# BASE_5: scrambled Halton
def halton(f, d, n, rng):
    return float(np.mean(f(qmc.Halton(d, scramble=True, seed=rng).random(n))))


# reflection orbit: each of M i.i.d. base points is reflected on the coordinates where a mask is 1
# base=None: i.i.d. base points; base=sobol_points: one scrambled Sobol' set of M base points
def orbit_mean(f, d, masks, n, rng, base=None):
    M = n // len(masks)
    assert M >= 1, "budget smaller than one orbit"
    u = (rng.random((M, d)) if base is None else base(d, M, rng))[:, None, :]
    pts = np.where(masks[None, :, :], 1.0 - u, u).reshape(-1, d)
    return float(np.mean(f(pts)))


# D1_B: masks = codewords of first-order Reed-Muller code RM(1, m), d = 2^m, columns randomly permuted
def rm_orbit(f, d, n, rng, base=None):
    m = int(np.log2(d))
    assert 2**m == d, "RM(1,m) orbit needs d = 2^m"
    j = np.arange(d)
    masks = []
    for a in range(d):
        for b in (0, 1):
            masks.append((np.array([bin(a & x).count("1") for x in j]) + b) % 2)
    masks = np.array(masks, dtype=bool)[:, rng.permutation(d)]
    return orbit_mean(f, d, masks, n, rng, base)


# CTRL_D1_B: same orbit size 2d, d random masks plus their complements (no code structure)
def random_orbit(f, d, n, rng, base=None):
    half = rng.integers(0, 2, (d, d)).astype(bool)
    return orbit_mean(f, d, np.vstack([half, ~half]), n, rng, base)


# iter 4: the same orbits on scrambled Sobol' base points (equal-footing comparison with BASE_2)
def rm_orbit_sobol(f, d, n, rng):
    return rm_orbit(f, d, n, rng, sobol_points)


def random_orbit_sobol(f, d, n, rng):
    return random_orbit(f, d, n, rng, sobol_points)


# BASE_3_sobol: global antithetic pairs (u, 1-u) over n//2 scrambled Sobol' base points
def antithetic_sobol(f, d, n, rng):
    u = sobol_points(d, n // 2, rng)
    return float(np.mean(f(np.vstack([u, 1.0 - u]))))


# zero-mean dictionary per coordinate: shifted Legendre P1, P2 and cos/sin(2 pi k u), k = 1, 2
def features(u):
    t = 2.0 * np.pi * u
    return np.hstack([np.sqrt(3) * (2 * u - 1), np.sqrt(5) * (6 * u**2 - 6 * u + 1),
                      np.cos(t), np.sin(t), np.cos(2 * t), np.sin(2 * t)])


# pointwise OLS control variate: intercept of y ~ 1 + H (controls have exact mean 0); coords capped so 6k+1 <= n/2
def ols_cv(y, u):
    k = max(1, min(u.shape[1], (len(y) // 2 - 1) // 6))
    X = np.hstack([np.ones((len(y), 1)), features(u[:, :k])])
    return float(np.linalg.lstsq(X.T @ X, X.T @ y, rcond=None)[0][0])  # normal equations: dictionary is near-orthonormal


# BASE_6: pointwise-OLS CV on i.i.d. MC points
def ols_cv_mc(f, d, n, rng):
    u = rng.random((n, d))
    return ols_cv(f(u), u)


# BASE_6_RQMC: pointwise-OLS CV on one full-budget scrambled Sobol' net (single-net counterpart of CTRL_D2_A)
def ols_cv_sobol(f, d, n, rng):
    u = sobol_points(d, n, rng)
    return ols_cv(f(u), u)


# R = 8 independent scrambled Sobol' nets of n // 8 points each
def sobol_replicates(d, n, rng, R=8):
    return [sobol_points(d, n // R, rng) for _ in range(R)]


# BASE_2_R8: plain mean over the same 8 Sobol' nets, no control variate (isolates net-splitting cost from CV gain)
def sobol_r8(f, d, n, rng):
    return float(np.mean(f(np.vstack(sobol_replicates(d, n, rng)))))


# CTRL_D2_A: pointwise-OLS CV on the same 8 Sobol' nets, no replicate-level gain (D2_A minus Stage 2)
def ols_cv_rqmc(f, d, n, rng):
    u = np.vstack(sobol_replicates(d, n, rng))
    return ols_cv(f(u), u)


# D2_A: leave-one-replicate-out OMP control (Stage 1) + shrunk replicate-level gain (Stage 2)
def d2a_cv(f, d, n, rng, R=8):
    nets = sobol_replicates(d, n, rng, R)
    y = [f(u) for u in nets]
    H = [features(u) for u in nets]
    K = min(8, d)
    out = []
    for r in range(R):
        tr = [s for s in range(R) if s != r]
        Ht, yt = np.vstack([H[s] for s in tr]), np.concatenate([y[s] for s in tr])
        # Stage 1: OMP picks up to K atoms, refit with intercept each step
        sel, res = [], yt - yt.mean()
        norms = np.linalg.norm(Ht, axis=0) + 1e-300
        for _ in range(K):
            score = np.abs(Ht.T @ res) / norms
            score[sel] = -1.0
            sel.append(int(np.argmax(score)))
            X = np.hstack([np.ones((len(yt), 1)), Ht[:, sel]])
            beta = np.linalg.lstsq(X.T @ X, X.T @ yt, rcond=None)[0]
            res = yt - X @ beta
        # composite zero-mean control h(u) = H_sel beta_sel
        Ih = np.array([np.mean(H[s][:, sel] @ beta[1:]) for s in range(R)])
        If = np.array([np.mean(y[s]) for s in range(R)])
        # Stage 2: replicate-level slope on the R-1 training replicates, James-Stein shrinkage, clamp [0, 1.5]
        a, b = If[tr] - If[tr].mean(), Ih[tr] - Ih[tr].mean()
        alpha_ols = (a @ b) / (b @ b + 1e-300)
        rho2 = min((a @ b) ** 2 / ((a @ a) * (b @ b) + 1e-300), 1 - 1e-12)
        shrink = max(0.0, 1.0 - 1.0 / ((R - 3) * rho2 / (1 - rho2) + 1e-300))
        alpha = float(np.clip(shrink * alpha_ols, 0.0, 1.5))
        out.append(If[r] - alpha * Ih[r])
    return float(np.mean(out))
