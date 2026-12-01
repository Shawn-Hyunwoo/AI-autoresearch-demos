"""유한 차원 로그행렬식 경계의 결정론적 반례 탐색."""

import json

import numpy as np


LD = np.longdouble
EPS = np.finfo(LD).eps
ABS_TOL = LD("1e-11")
DIMENSIONS = (8, 16, 32, 64)


def gap_terms(positions, center, base):
    """z - log(1 + z), z = (값 - 평균) / 평균."""
    mean = base + center
    z = (positions - center) / mean
    result = np.empty_like(z)
    small = np.abs(z) < LD("0.001")
    x = z[small]
    result[small] = x * x * (LD(1) / 2 - x / 3 + x**2 / 4 - x**3 / 5 + x**4 / 6)
    left = z < LD("-0.5")
    middle = ~(small | left)
    result[middle] = z[middle] - np.log1p(z[middle])
    # 1+z가 반올림으로 0이 될 수 있어 분자와 평균을 그대로 사용한다.
    result[left] = z[left] - np.log((base + positions[left]) / mean)
    return result


def extremizer(n, mean, distance, variance, reflect=False):
    """구간 너비를 단위로 사용해 정리의 경계 스펙트럼을 구한다."""
    q = n * distance**2 / (distance**2 + variance)
    assert q >= 1 - 32 * EPS * n
    # q가 n에 가까워 반올림되더라도 k=0 영역의 편차를 직접 계산한다.
    if q >= n - 1:
        offset = np.sqrt(variance / (n - 1))
        deviations = np.full(n, offset, dtype=LD)
        deviations[0] = -(n - 1) * offset
        return mean - deviations if reflect else mean + deviations, q

    nearest_integer = np.rint(q)
    if abs(q - nearest_integer) <= 32 * EPS * n:
        q = nearest_integer
    j = int(np.floor(q))
    theta = q - j
    c = (distance**2 + variance) / distance
    alpha = c * q * theta / (q + np.sqrt(j * q * (1 - theta)))
    beta = (n * distance - alpha) / j
    positions = np.concatenate((np.zeros(n - 1 - j, dtype=LD), [alpha], np.full(j, beta)))
    return (1 - positions if reflect else positions), q


def perturbations(positions, m, width):
    yield "원점", positions, m, width
    directions = (
        np.ones(len(positions)),
        -np.ones(len(positions)),
        np.where(np.arange(len(positions)) % 2 == 0, -0.5, 1),
    )
    for size in (LD("1e-3"), LD("1e-1")):
        for index, direction in enumerate(directions, 1):
            slack = np.where(direction > 0, 1 - positions, positions)
            yield (
                f"{size:g}/{index}",
                positions + size * direction * slack,
                m * (1 + size * direction[0]),
                width * (1 - size * direction[-1]),
            )


def probe(positions, m, width):
    n = len(positions)
    base = m / width
    center = np.mean(positions)
    variance = np.mean((positions - center)**2)
    actual = np.mean(gap_terms(positions, center, base))
    if np.ptp(positions) == 0:
        return {"actual": actual, "upper": LD(0), "lower": LD(0)}, {
            "상수 스펙트럼의 실제 격차": abs(actual) - ABS_TOL
        }

    top, q = extremizer(n, center, center, variance)
    bottom, _ = extremizer(n, center, np.mean(1 - positions), variance, reflect=True)
    failures = {}
    for name, candidate in (("상계", top), ("하계", bottom)):
        slack = 128 * EPS
        failures[f"{name} 달성 스펙트럼의 구간 위반"] = max(
            -np.min(candidate), np.max(candidate) - 1
        ) - slack
        failures[f"{name} 달성 스펙트럼의 평균 불일치"] = abs(
            np.mean(candidate) - center
        ) - slack
        candidate_variance = np.mean((candidate - center)**2)
        failures[f"{name} 달성 스펙트럼의 분산 불일치"] = abs(
            candidate_variance - variance
        ) - slack * np.sqrt(variance)

    upper = np.mean(gap_terms(np.clip(top, 0, 1), center, base))
    lower = np.mean(gap_terms(np.clip(bottom, 0, 1), center, base))
    c = center + variance / center
    p = variance / (variance + center**2)
    endpoints = gap_terms(np.array([0, 1], dtype=LD), center, base)
    radau = p * endpoints[0] + (1 - p) * gap_terms(np.array([c]), center, base)[0]
    secant = (1 - center) * endpoints[0] + center * endpoints[1]
    ratio_limit = endpoints[0] / endpoints[1] * ((1 - center) / center)**2
    theta = q - np.floor(q)
    r = np.sqrt(1 - theta)
    tangent_errors = gap_terms(np.array([0, c * (1 - r)]), c, base)
    envelope = (1 - theta) * tangent_errors[0] / n
    leading = envelope - tangent_errors[1] / n
    remainder = LD("1.5") * (c / base)**2 / (n * int(q))

    failures.update({
        "실제 격차가 상계 초과": actual - upper - ABS_TOL,
        "실제 격차가 하계 미만": lower - actual - ABS_TOL,
        "유한 차원 경계가 연속 경계 초과": upper - radau - ABS_TOL,
        "연속 경계가 할선 경계 초과": radau - secant - ABS_TOL,
        "상계 대 실제값 비율 경계 위반": upper / actual / ratio_limit - 1 - ABS_TOL,
        "연속 경계와의 차이 포락선 위반": radau - upper - envelope - ABS_TOL,
        "선도항 오차 경계 위반": abs(radau - upper - leading) - remainder - ABS_TOL,
    })
    return {"actual": actual, "upper": upper, "lower": lower}, failures


def loose_lower_bounds():
    for name, eigenvalues, coefficient in (
        ("정수 극한", [1, 1, 4], LD(1) / 3),
        ("비정수 극한", [1, 1, 1, 5], LD(1) / 4),
        ("유계 극한", [7, 8, 9, 10], LD(0)),
    ):
        eigs = np.array(eigenvalues, dtype=LD)
        for m in (LD("1e-5"), LD("1e-10"), LD("1e-30"), LD("1e-150")):
            width = np.max(eigs) - m
            yield f"느슨한 하한과 {name}", (eigs - m) / width, m, width, coefficient


def run():
    categories = {
        "extreme": [
            ("한쪽 끝점 하나", [0, 0, 0, 0, 0, 0, 0, 1], "0.1", "1"),
            ("반대편 끝점 하나", [0, 1, 1, 1, 1, 1, 1, 1], "0.1", "1"),
            ("큰 절대 스케일", [0, 0.125, 0.5, 1], "1e200", "1e201"),
            ("작은 절대 스케일", [0, 0.125, 0.5, 1], "1e-200", "1e-199"),
            ("최소 비상수 차원", [0, 1], "1e-7", "1"),
            ("여러 겹의 끝점", [0] * 86 + [0.375] + [1] * 170, "0.05", "1"),
        ],
        "singular": [
            ("거의 특이한 실제 스펙트럼", [0, 0, 0.25, 1], "1e-7", "1"),
            ("상하한이 거의 같음", [0, 0.25, 0.25, 1], "1", "1e-14"),
            ("평균이 하한에 접근", [0, 0, 1e-8, 2e-8], "1", "1"),
            ("분산이 거의 영", [0.5 - 1e-10, 0.5, 0.5, 0.5 + 1e-10], "1", "1"),
            ("분산이 영", [0.5, 0.5, 0.5, 0.5], "1", "1"),
        ],
        "equality": [
            ("정수 중복도", [0, 0, 0.75, 0.75], "0.2", "1"),
            ("정수 중복도 바로 아래", [0, 0, 0.75 - 1e-6, 0.75], "0.2", "1"),
            ("정수 중복도 바로 위", [0, 1e-7, 0.75, 0.75], "0.2", "1"),
            ("비정수 상계 등호", [0, 0.25, 0.75, 0.75], "0.2", "1"),
            ("비정수 하계 등호", [0.25, 0.25, 0.75, 1], "0.2", "1"),
            ("상하계 동시 등호", [0, 0, 0.375, 1, 1, 1], "0.2", "1"),
        ],
        "typical": [
            ("등간격 복제", [0, LD(1) / 3, LD(2) / 3, 1], "1", "3"),
            ("비대칭 복제", [0, 0.06, 0.15, 0.28, 0.45, 0.71, 0.9, 1], "0.3", "1"),
            ("끝점 미접촉", [0.12, 0.24, 0.4, 0.65, 0.77, 0.88], "0.4", "1"),
        ],
    }
    singular_limits = {}
    for name, positions, m, width, coefficient in loose_lower_bounds():
        categories["singular"].append((name, positions, m, width))
        singular_limits[name] = coefficient

    by_category = dict.fromkeys(categories, 0)
    counterexamples = []
    replication = {}
    previous_limits = {}
    for category, seeds in categories.items():
        for name, positions, m, width in seeds:
            variants = perturbations(np.array(positions, dtype=LD), LD(m), LD(width))
            for variant, x, base, span in variants:
                dimensions = DIMENSIONS if name.endswith("복제") else (len(x),)
                rows = []
                for n in dimensions:
                    replicated = np.tile(x, n // len(x))
                    values, failures = probe(replicated, base, span)
                    by_category[category] += 1
                    if variant == "원점":
                        if name in ("정수 중복도", "비정수 상계 등호", "상하계 동시 등호"):
                            failures["상계 등호 불일치"] = abs(values["upper"] - values["actual"]) - ABS_TOL
                        if name in ("비정수 하계 등호", "상하계 동시 등호"):
                            failures["하계 등호 불일치"] = abs(values["lower"] - values["actual"]) - ABS_TOL
                        if name in singular_limits:
                            regular_part = values["upper"] + singular_limits[name] * np.log(base)
                            if base == LD("1e-150"):
                                # 끝 두 점에서 로그 발산항을 뺀 잔차가 더 변하는지 본다.
                                failures["느슨한 하한에서 발산 계수 불일치"] = (
                                    abs(regular_part - previous_limits[name]) - ABS_TOL
                                )
                            previous_limits[name] = regular_part
                    if len(dimensions) > 1:
                        ratio = values["upper"] / values["actual"]
                        max_ratio = values["upper"] / values["lower"]
                        failures["복제 배증 비율 감소"] = (
                            rows[-1]["ratio"] - ratio - ABS_TOL if rows else -ABS_TOL
                        )
                        rows.append({"n": n, **{k: float(v) for k, v in values.items()},
                                     "ratio": float(ratio), "max_ratio": float(max_ratio)})
                    for key, value in values.items():
                        if not np.isfinite(value):
                            failures[f"{key}이 유한하지 않음"] = LD(np.inf)
                    check, excess = max(failures.items(), key=lambda item: item[1])
                    if excess > 0:
                        counterexamples.append((
                            excess,
                            {"category": category, "case": name, "variant": variant,
                             "n": n, "m": float(base), "M": float(base + span),
                             "positions": [float(value) for value in x], "check": check,
                             "excess": float(excess) if np.isfinite(excess) else None},
                        ))
                if rows:
                    replication[f"{name}/{variant}"] = rows

    max_sampled = [max(rows[i]["ratio"] for rows in replication.values())
                   for i in range(len(DIMENSIONS))]
    max_fixed_moments = [max(rows[i]["max_ratio"] for rows in replication.values())
                         for i in range(len(DIMENSIONS))]
    growing = any(
        np.all(np.diff(values) > ABS_TOL)
        for values in (max_sampled, max_fixed_moments,
                       *([row["ratio"] for row in rows] for rows in replication.values()))
    )
    assert all(by_category.values()) and replication
    assert all(len(rows) == len(DIMENSIONS) for rows in replication.values())
    print(json.dumps({"dimensions": DIMENSIONS, "max_sampled_ratio": max_sampled,
                      "max_fixed_moments_ratio": max_fixed_moments,
                      "replicated_example": replication["등간격 복제/원점"]}))
    print(json.dumps({
        "tested_cases": sum(by_category.values()),
        "by_category": by_category,
        "no_equality_reason": None,
        "counterexamples_found": len(counterexamples),
        "worst_counterexample": max(counterexamples, key=lambda item: item[0])[1]
        if counterexamples else None,
        "tightness_ok": not growing,
    }, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    run()
