"""SPD 로그행렬식 경계와 차원 배증 예측의 표적 검증."""

import json

import numpy as np
from scipy.optimize import brentq, minimize


REAL = np.longdouble
DIMENSIONS = (8, 16, 32, 64)
CATEGORIES = ("extreme", "singular", "equality", "typical")
TOL = REAL("2e-11")


def tangent_gap(x, center, delta):
    # 일차항을 먼저 없애서 거의 스칼라인 스펙트럼에서도 비율을 계산한다.
    x, delta = np.broadcast_arrays(x, delta)
    t = delta / center
    small = np.abs(t) < REAL("1e-3")
    tail = t < -REAL("0.5")
    regular = ~(small | tail)
    result = np.empty_like(t)
    z = t[small]
    result[small] = z**2 * (1 / REAL(2) - z / 3 + z**2 / 4 - z**3 / 5 + z**4 / 6)
    result[tail] = np.log(center) - np.log(x[tail]) + t[tail]
    result[regular] = t[regular] - np.log1p(t[regular])
    return result


def edge_profile(n, d, variance):
    s = d**2 + variance
    q = n * d**2 / s
    assert q >= 1 - TOL
    j = min(n - 1, max(1, int(np.floor(q))))
    theta = np.clip(q - j, 0, 1)
    slack = n * variance / s if j == n - 1 else 1 - theta
    c = s / d
    root = np.sqrt(j * q * slack)
    alpha = c * q * theta / (q + root)
    beta = (q * c - alpha) / j
    k = n - 1 - j
    # 중심으로부터의 편차도 별도로 구해 뺄셈 상쇄를 줄인다.
    offsets = np.array([0, alpha, beta], dtype=REAL)
    centered = np.array([-d, (k * d - c * root) / (j + 1),
                         (k * d + c * root / j) / (j + 1)], dtype=REAL)
    return offsets, centered, np.array([k, 1, j]), theta, slack


def assess(eigs, m, M, expected=None):
    n = eigs.size
    assert 0 < m <= eigs.min() <= eigs.max() <= M and m < M
    shifted = eigs - eigs.min()
    centered = shifted - shifted.mean()
    variance = np.mean(centered**2)
    if variance == 0:
        assert np.all(eigs == eigs[0])
        return {"actual": 0., "upper": 0., "lower": 0.}, []

    mu = eigs.min() + shifted.mean()
    d, d_hi = np.mean(eigs - m), np.mean(M - eigs)
    actual = np.mean(tangent_gap(eigs, mu, centered))
    off, dev, count, theta, slack = edge_profile(n, d, variance)
    off_hi, dev_hi, count_hi, _, _ = edge_profile(n, d_hi, variance)
    upper_nodes, lower_nodes = m + off, M - off_hi
    upper = np.dot(count, tangent_gap(upper_nodes, mu, dev)) / n
    if np.any(lower_nodes <= 0):
        return {"actual": float(actual), "upper": float(upper)}, [
            ("reflected_candidate_nonpositive", float((m - lower_nodes.min()) / m))]
    lower = np.dot(count_hi, tangent_gap(lower_nodes, mu, -dev_hi)) / n
    p = variance / (variance + d**2)
    c = d + variance / d
    b_inf = m + c
    cont = (p * tangent_gap(m, mu, -d)
            + (d**2 / (variance + d**2)) * tangent_gap(b_inf, mu, variance / d))
    trace = (d_hi * tangent_gap(m, mu, -d) + d * tangent_gap(M, mu, d_hi)) / (M - m)
    cap = (tangent_gap(m, mu, -d) / tangent_gap(M, mu, d_hi)) * (d_hi / d)**2
    g0 = tangent_gap(m, b_inf, -c)
    root = np.sqrt(slack)
    leading = slack * g0 - tangent_gap(m + c * theta / (1 + root), b_inf, -c * root)
    r_bound = REAL("1.5") * (c / m)**2 / (n * count[-1])
    gap = cont - upper
    relative = max(upper, actual, lower)
    width = M - m
    checks = {
        "upper_bound": (actual - upper) / relative,
        "lower_bound": (lower - actual) / relative,
        "upper_candidate_outside_box": (upper_nodes.max() - M) / width,
        "lower_candidate_outside_box": (m - lower_nodes.min()) / width,
        "continuous_bound": -gap / cont,
        "trace_bound": (cont - trace) / trace,
        "quantization_bound": (gap - slack * g0 / n) / cont,
        "quantization_remainder": (abs(gap - leading / n) - r_bound) / cont,
        "ratio_bound": upper / actual / cap - 1,
    }
    for label, offsets, weights in (("upper", dev, count), ("lower", -dev_hi, count_hi)):
        checks[label + "_mean"] = abs(np.dot(weights, offsets) / n) / np.sqrt(variance)
        checks[label + "_variance"] = abs(np.dot(weights, offsets**2) / (n * variance) - 1)
    if expected in ("upper", "both"):
        checks["upper_equality"] = abs(upper - actual) / relative
    if expected in ("lower", "both"):
        checks["lower_equality"] = abs(lower - actual) / relative

    values = {"actual": float(actual), "upper": float(upper), "lower": float(lower),
              "continuous": float(cont), "ratio": float(upper / actual)}
    failures = [(name, float(error)) for name, error in checks.items() if error > TOL]
    return values, failures


def perturbations(eigs, m, M):
    width = np.ptp(eigs) or M - m
    scale = np.minimum(eigs, width)
    idx = np.arange(eigs.size)
    directions = (np.where(idx % 2, -1, 1),
                  np.linspace(-1, 1, eigs.size, dtype=REAL),
                  np.where(idx == 0, -1, REAL("0.5")))
    for relative in (REAL("1e-3"), REAL("1e-1")):
        for index, direction in enumerate(directions, 1):
            delta = relative * scale * direction
            trial = eigs + delta
            trial = np.where((trial < m) | (trial > M), eigs - delta, trial)
            yield f"{relative}/{index}", np.clip(trial, m, M)


def seeds():
    for n in DIMENSIONS:
        repeated = np.tile(np.array([1, 2, 3, 4], dtype=REAL), n // 4)
        yield "extreme", "한 좌표만 상단", [1] * (n - 1) + [9], 1, 9, "both"
        yield "extreme", "한 좌표만 하단", [1] + [9] * (n - 1), 1, 9, "both"
        for scale in (REAL("1e-150"), REAL("1e150")):
            yield "extreme", f"단위 배율 {scale:.0e}", repeated * scale, scale, 4 * scale, None

        for m in (REAL("1e-6"), REAL("1e-12"), REAL("1e-90")):
            yield "singular", f"느슨한 하한 {m:.0e}", repeated, m, 4, None
            yield "singular", f"실제 최소 고윳값 {m:.0e}", [m, *repeated[1:]], m, 4, None
        near_one = 1 + (repeated - 1) * REAL("1e-12")
        yield "singular", "좁은 구간", near_one, 1, near_one.max(), None
        yield "singular", "평균이 하한에 근접", near_one, 1, 4, None
        yield "singular", "거의 스칼라와 느슨한 구간", near_one, REAL("0.5"), 4, None
        yield "singular", "분산 영", np.ones(n, dtype=REAL), REAL("0.5"), 2, None

        j = n // 2
        for alpha in (0, REAL("1e-10"), REAL("0.4"), 1 - REAL("1e-10"), 1):
            shape = np.array([0] * (n - 1 - j) + [alpha] + [1] * j, dtype=REAL)
            yield "equality", f"상계 중간값 {alpha}", 1 + shape, 1, 2, "upper"
            yield "equality", f"하계 중간값 {alpha}", 2 - shape, 1, 2, "lower"
        yield "equality", "하한 비활성", [2] + [3] * (n - 1), 1, 4, "upper"

        yield "typical", "동일 분포 복제", repeated, 1, 4, None
        yield "typical", "균일 격자", np.linspace(1, 10, n, dtype=REAL), 1, 10, None
        yield "typical", "두 군집", np.r_[np.linspace(1, 2, n // 2),
                                            np.linspace(4, 7, n // 2)], 1, 7, None

    yield "typical", "최소 비자명 차원", [2, 5], 1, 6, "both"
    yield "equality", "홀수 차원 비정수", [1, REAL("1.5"), 3], 1, 3, "upper"
    t = REAL("0.25")
    M = REAL(brentq(lambda r: 1 / np.log(r) - 1 / (r - 1) - t, 2., 1000.))
    yield "equality", "Specht 상계와 일치", [1, 1, 1, M], 1, M, "both"
    for m in (REAL("1e-3"), REAL("1e-6"), REAL("1e-12"), REAL("1e-90")):
        yield "singular", "Rodin 분산 임계점", [1, 1, 4], m, 4, None


def optimizer_checks(eigs, m, M, bounds):
    eigs = np.asarray(eigs, dtype=float)
    mu, variance = eigs.mean(), eigs.var()
    constraints = {"type": "eq",
                   "fun": lambda x: [x.mean() - mu, np.mean((x - mu)**2) - variance],
                   "jac": lambda x: np.vstack([np.ones_like(x), 2 * (x - mu)]) / x.size}
    trials, failures = 0, []
    for sign, key in ((1, "upper"), (-1, "lower")):
        result = minimize(lambda x: sign * np.log(x).mean(), eigs, method="SLSQP",
                          jac=lambda x: sign / (x.size * x), constraints=constraints,
                          bounds=[(m, M)] * eigs.size, options={"ftol": 1e-13, "maxiter": 120})
        if result.success and np.max(np.abs(constraints["fun"](result.x))) <= 1e-10:
            trials += 1
            gap = np.log(mu) - np.mean(np.log(result.x))
            error = sign * (gap - bounds[key])
            if error > 1e-9:
                failures.append(("slsqp_" + key, float(error)))
    return trials, failures


def main():
    by_category = dict.fromkeys(CATEGORIES, 0)
    maxima, matched = {}, {}
    threshold = []
    failures = []
    optimizer_successes = 0
    for category, label, eigs, m, M, expected in seeds():
        eigs, m, M = np.asarray(eigs, dtype=REAL), REAL(m), REAL(M)
        n = eigs.size
        for variant, trial in [("기준", eigs), *perturbations(eigs, m, M)]:
            by_category[category] += 1
            values, problems = assess(trial, m, M, expected if variant == "기준" else None)
            row = {"category": category, "probe": label, "variant": variant, "n": n,
                   "m": float(m), "M": float(M), **values}
            if n in DIMENSIONS and "ratio" in row:
                if n not in maxima or row["ratio"] > maxima[n]["ratio"]:
                    maxima[n] = row
            if variant == "기준" and label == "동일 분포 복제":
                matched[n] = row
            if variant == "기준" and label == "Rodin 분산 임계점":
                threshold.append(row)
            if variant == "기준" and category == "typical" and n == DIMENSIONS[0]:
                successes, optimizer_problems = optimizer_checks(trial, m, M, values)
                optimizer_successes += successes
                problems.extend(optimizer_problems)
            if problems:
                claim, violation = max(problems, key=lambda pair: pair[1])
                failures.append({**row, "claim": claim, "violation": violation,
                                 "eigenvalues": trial.astype(float).tolist()})

    assert all(by_category.values()) and optimizer_successes > 0
    max_ratios = [maxima[n]["ratio"] for n in DIMENSIONS]
    matched_ratios = [matched[n]["ratio"] for n in DIMENSIONS]
    tightness_ok = not any(np.all(np.diff(ratios) > 1e-9) for ratios in
                           (max_ratios, matched_ratios))
    print(json.dumps({"max_by_dimension": list(maxima.values()),
                      "matched_by_dimension": list(matched.values()),
                      "rodin_threshold": threshold, "slsqp_successes": optimizer_successes},
                     ensure_ascii=False, allow_nan=False))
    print(json.dumps({"tested_cases": sum(by_category.values()), "by_category": by_category,
                      "no_equality_reason": None, "counterexamples_found": len(failures),
                      "worst_counterexample": max(failures, key=lambda row: row["violation"],
                                                  default=None), "tightness_ok": tightness_ok},
                     ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
