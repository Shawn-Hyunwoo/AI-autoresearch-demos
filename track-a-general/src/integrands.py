"""Benchmark integrands on [0, 1]^d built from an instance spec (family, dim, params)."""

import numpy as np
from estimator import oscillatory_sum, smooth_product


def make_integrand(inst):
    fam, p = inst["family"], {k: np.asarray(v, dtype=np.float64) for k, v in inst["params"].items()}
    if fam == "smooth_product":
        return smooth_product
    if fam == "oscillatory_sum":
        return oscillatory_sum
    if fam == "genz_oscillatory":  # cos(2*pi*w + sum c_i u_i)
        return lambda u: np.cos(2.0 * np.pi * p["w"] + u @ p["c"])
    if fam == "genz_product_peak":  # prod 1 / (a_i^-2 + (u_i - w_i)^2)
        return lambda u: np.prod(1.0 / (p["a"] ** -2 + (u - p["w"]) ** 2), axis=1)
    if fam == "genz_gaussian":  # exp(-sum a_i^2 (u_i - w_i)^2)
        return lambda u: np.exp(-np.sum(p["a"] ** 2 * (u - p["w"]) ** 2, axis=1))
    if fam == "genz_continuous":  # exp(-sum a_i |u_i - w_i|)
        return lambda u: np.exp(-np.sum(p["a"] * np.abs(u - p["w"]), axis=1))
    if fam == "sobol_g":  # prod (|4 u_i - 2| + a_i) / (1 + a_i)
        return lambda u: np.prod((np.abs(4.0 * u - 2.0) + p["a"]) / (1.0 + p["a"]), axis=1)
    raise ValueError(f"unknown family {fam}")
