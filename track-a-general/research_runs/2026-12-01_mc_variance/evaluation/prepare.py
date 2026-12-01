"""Build fixed integrand instances per regime; exact integrals go only to $AR_HIDDEN_DIR."""

import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import erf

HERE = Path(__file__).resolve().parent
HIDDEN = Path(os.environ["AR_HIDDEN_DIR"])
N_REPS = 32  # independent randomizations per instance; RMSE is taken over these
FAMILIES = ["smooth_product", "oscillatory_sum", "genz_oscillatory", "genz_product_peak",
            "genz_gaussian", "genz_continuous", "sobol_g"]
# regime -> (families, dims, n_samples, instances per (family, dim)); all dims are powers of two
REGIMES = {
    "main":           (FAMILIES, [4, 16, 32], 4096, 1),
    "dim_low":        (FAMILIES, [2, 4], 4096, 1),
    "dim_high":       (FAMILIES, [64, 128], 4096, 1),
    "budget_small":   (FAMILIES, [8, 16], 256, 1),
    "budget_large":   (FAMILIES, [8, 16], 16384, 1),
    "budget_nonpow2": (FAMILIES, [8, 16], 3000, 1),  # Sobol balance breaks off powers of two; reported separately
    "osc_phase":      (["genz_oscillatory"], [8, 32], 4096, 8),  # antithetic failure map: random phase w and frequency
}


# instance parameters: Genz-style random shapes w_i and per-coordinate scales v_i, difficulty normalized by d
def draw_params(fam, d, rng):
    v = rng.uniform(0.5, 1.5, d)
    if fam in ("smooth_product", "oscillatory_sum"):
        return {}
    if fam == "genz_oscillatory":  # std of the linear phase sum c_i u_i drawn in [0.5, 3] rad
        return {"c": (v * rng.uniform(0.5, 3.0) * np.sqrt(12.0) / np.linalg.norm(v)).tolist(), "w": float(rng.uniform())}
    if fam == "genz_product_peak":
        return {"a": (v * rng.uniform(1.0, 4.0) * d ** -0.25).tolist(), "w": rng.uniform(0, 1, d).tolist()}
    if fam == "genz_gaussian":
        return {"a": (v * rng.uniform(1.0, 3.0) * d ** -0.25).tolist(), "w": rng.uniform(0, 1, d).tolist()}
    if fam == "genz_continuous":
        return {"a": (v * rng.uniform(2.0, 8.0) * d ** -0.5).tolist(), "w": rng.uniform(0, 1, d).tolist()}
    if fam == "sobol_g":
        return {"a": (v * rng.uniform(0.3, 1.5) * np.sqrt(d)).tolist()}


# per-coordinate closed-form E[g_i] and E[g_i^2] for product families (Genz integrals, Kaarnioja 2025)
def factor_moments(fam, p):
    a = np.asarray(p.get("a", 0.0)); w = np.asarray(p.get("w", 0.0))
    if fam == "genz_product_peak":
        m1 = a * (np.arctan(a * (1 - w)) + np.arctan(a * w))
        b = 1 / a
        F = lambda t: t / (2 * b**2 * (b**2 + t**2)) + np.arctan(t / b) / (2 * b**3)
        return m1, F(1 - w) - F(-w)
    if fam == "genz_gaussian":
        G = lambda s: np.sqrt(np.pi) / (2 * s) * (erf(s * (1 - w)) + erf(s * w))
        return G(a), G(np.sqrt(2) * a)
    if fam == "genz_continuous":
        C = lambda s: (2 - np.exp(-s * w) - np.exp(-s * (1 - w))) / s
        return C(a), C(2 * a)
    if fam == "sobol_g":
        return np.ones_like(a), (4 / 3 + 2 * a + a**2) / (1 + a) ** 2


# exact integral and standard deviation of f under U([0,1]^d); sd only rescales RMSE to plain-MC units
def exact_and_sd(fam, d, p):
    if fam == "smooth_product":
        m1, m2 = ((np.exp(1 / d) - 1) * d) ** d, ((np.exp(2 / d) - 1) * d / 2) ** d
        return m1, np.sqrt(m2 - m1**2)
    if fam == "oscillatory_sum":  # additive: Var = Var(cos(2 pi u) + u^2/2) / d
        return 1 / 6, np.sqrt((0.5 + 1 / (2 * np.pi**2) + 0.05 - 1 / 36) / d)
    if fam == "genz_oscillatory":
        c, th = np.asarray(p["c"]), 2 * np.pi * p["w"]
        m1 = np.cos(th + c.sum() / 2) * np.prod(2 * np.sin(c / 2) / c)
        m2 = 0.5 + 0.5 * np.cos(2 * th + c.sum()) * np.prod(np.sin(c) / c)
        return m1, np.sqrt(m2 - m1**2)
    g1, g2 = factor_moments(fam, p)
    log_m1, log_ratio = np.sum(np.log(g1)), np.sum(np.log(g2 / g1**2))
    return np.exp(log_m1), np.exp(log_m1) * np.sqrt(np.expm1(log_ratio))


# self-check: closed-form 1D factor moments agree with numerical quadrature
def check_factor_moments():
    rng = np.random.default_rng(123)
    g = {"genz_product_peak": lambda x, a, w: 1 / (a**-2 + (x - w) ** 2),
         "genz_gaussian": lambda x, a, w: np.exp(-(a**2) * (x - w) ** 2),
         "genz_continuous": lambda x, a, w: np.exp(-a * abs(x - w)),
         "sobol_g": lambda x, a, w: (abs(4 * x - 2) + a) / (1 + a)}
    for fam, fn in g.items():
        a, w = rng.uniform(0.2, 5.0), rng.uniform()
        m1, m2 = factor_moments(fam, {"a": [a], "w": [w]})
        q1 = quad(lambda x: fn(x, a, w), 0, 1, points=[w, 0.5])[0]
        q2 = quad(lambda x: fn(x, a, w) ** 2, 0, 1, points=[w, 0.5])[0]
        assert np.allclose([m1[0], m2[0]], [q1, q2], rtol=1e-10), fam
    q1 = quad(lambda x: np.cos(2 * np.pi * x) + 0.5 * x**2, 0, 1)[0]
    q2 = quad(lambda x: (np.cos(2 * np.pi * x) + 0.5 * x**2) ** 2, 0, 1)[0]
    assert np.isclose(np.sqrt((q2 - q1**2) / 4), exact_and_sd("oscillatory_sum", 4, {})[1], rtol=1e-10)


# build one regime: inputs (no answers) to input_dir, exact/sd/budget to answer_dir
def build(regime, tag, seed, input_dir, answer_dir):
    fams, dims, n, k = REGIMES[regime]
    rng = np.random.default_rng(seed)
    insts, ref = [], {}
    for fam in fams:
        for d in dims:
            for j in range(k):
                iid = f"{tag}-{regime}-{fam}-d{d}-{j}"
                p = draw_params(fam, d, rng)
                exact, sd = exact_and_sd(fam, d, p)
                assert np.isfinite(exact) and np.isfinite(sd) and sd > 0, iid
                insts.append({"id": iid, "family": fam, "dim": d, "n_samples": n, "params": p})
                ref[iid] = {"exact": float(exact), "sd": float(sd), "n_samples": n}
    input_dir.mkdir(parents=True, exist_ok=True); answer_dir.mkdir(parents=True, exist_ok=True)
    (input_dir / "instances.json").write_text(json.dumps({"regime": regime, "n_reps": N_REPS, "instances": insts}, indent=1))
    (answer_dir / "reference.json").write_text(json.dumps({"regime": regime, "n_reps": N_REPS, "instances": ref}, indent=1))
    return len(insts)


# dev inputs (seen during experiments) and final holdout (fresh parameter draws, new ids, same files/format);
# smooth_product and oscillatory_sum have no parameters, so their final instances are the same functions under new ids
if __name__ == "__main__":
    check_factor_moments()
    for i, regime in enumerate(REGIMES):
        nd = build(regime, "dev", 1000 + i, HERE / "inputs" / regime, HIDDEN / regime)
        nf = build(regime, "final", 9000 + i, HIDDEN / "final" / "inputs" / regime, HIDDEN / "final" / regime)
        print(f"{regime}: dev {nd} instances, final {nf} instances")
    sys.exit(0)
