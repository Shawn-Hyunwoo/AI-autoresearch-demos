# Hutch++ 논문 6.1절(그림 1) 합성 행렬 실험: Hutchinson, Hutch++, NA-Hutch++의 상대오차를 m 격자에서 잰다.
# 실행: python src/hutchpp_synthetic.py <config.json> <result_dir> [d] [trials]   (난수 시드: 환경변수 AR_SEED)
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace_baseline import hutchinson_trace, power_law_eigenvalues

# 문제 정의: prepare.py가 만든 설정을 읽고, d와 반복 횟수만 argv로 줄일 수 있다
cfg = json.load(open(sys.argv[1]))
out_dir = sys.argv[2]
d = int(sys.argv[3]) if len(sys.argv) > 3 else cfg["d"]
trials = int(sys.argv[4]) if len(sys.argv) > 4 else cfg["trials"]
seed = int(os.environ.get("AR_SEED", "0"))
m_grid = cfg["m_grid"]
cs = cfg["c_values"]
c1, c2, c3 = cfg["na_constants"]


def hutchpp(matvec, d, m, rng):
    # Algorithm 1: S, G에 m/3열씩, Q = orth(AS), tr(Q^T A Q) + (3/m) tr(G^T (I-QQ^T) A (I-QQ^T) G)
    k = m // 3
    S = rng.choice([-1.0, 1.0], size=(d, k))
    G = rng.choice([-1.0, 1.0], size=(d, k))
    Q, _ = np.linalg.qr(matvec(S), mode="reduced")
    G = G - Q @ (Q.T @ G)
    return float(np.trace(Q.T @ matvec(Q)) + np.trace(G.T @ matvec(G)) / k)


def na_hutchpp(matvec, d, m, rng):
    # Algorithm 2: S(c1 m), R(c2 m), G(c3 m)열, Z=AR, W=AS, pinv는 numpy 기본 허용오차
    S = rng.choice([-1.0, 1.0], size=(d, round(c1 * m)))
    R = rng.choice([-1.0, 1.0], size=(d, round(c2 * m)))
    G = rng.choice([-1.0, 1.0], size=(d, round(c3 * m)))
    Z, W, AG = matvec(R), matvec(S), matvec(G)
    P = np.linalg.pinv(S.T @ Z)
    low = np.trace(P @ (W.T @ Z))
    return float(low + (np.trace(G.T @ AG) - np.trace(G.T @ Z @ P @ (W.T @ G))) / G.shape[1])


# 행렬 구성: 가우시안 행렬을 QR로 직교화한 Q 하나(고정 시드)를 모든 c에 공유, A = Q^T Λ Q
t0 = time.perf_counter()
Q = np.linalg.qr(np.random.default_rng(cfg["q_seed"]).standard_normal((d, d)))[0]
t_q = time.perf_counter() - t0

rng = np.random.default_rng(seed)
methods = ["hutchinson", "hutchpp", "nahutchpp"]
res = {"d": d, "trials": trials, "seed": seed, "m_grid": m_grid, "c_values": cs,
       "fro_over_tr": {}, "true_trace": {}, "median": {k: {} for k in methods},
       "q25": {k: {} for k in methods}, "q75": {k: {} for k in methods},
       "matvecs": {k: {} for k in methods}, "time_sec": {"build_q": t_q}}
for c in cs:
    lam = power_law_eigenvalues(d, c)
    A = Q.T @ (lam[:, None] * Q)
    tr = float(np.sum(lam))
    res["fro_over_tr"][str(c)] = float(np.linalg.norm(A, "fro") / np.trace(A))
    res["true_trace"][str(c)] = tr
    for k in methods:
        t0 = time.perf_counter()
        med, q25, q75, used = [], [], [], []
        for m in m_grid:
            calls = [0]

            def matvec(X):
                calls[0] += X.shape[1]
                return A @ X

            errs = []
            for _ in range(trials):
                if k == "hutchinson":
                    est = hutchinson_trace(matvec, d, m, seed=int(rng.integers(2**62)))
                elif k == "hutchpp":
                    est = hutchpp(matvec, d, m, rng)
                else:
                    est = na_hutchpp(matvec, d, m, rng)
                errs.append(abs(est - tr) / tr)
            med.append(float(np.median(errs)))
            q25.append(float(np.percentile(errs, 25)))
            q75.append(float(np.percentile(errs, 75)))
            used.append(calls[0] / trials)  # 시행당 평균 matvec 수
        res["median"][k][str(c)], res["q25"][k][str(c)], res["q75"][k][str(c)] = med, q25, q75
        res["matvecs"][k][str(c)] = used
        res["time_sec"][f"{k}_c{c}"] = time.perf_counter() - t0
        print(f"c={c} {k}: median rel err m={m_grid[0]}: {med[0]:.3e}, m={m_grid[-1]}: {med[-1]:.3e} "
              f"({res['time_sec'][f'{k}_c{c}']:.1f}s)", flush=True)

# 결과 저장: 모든 주장이 같은 실행 결과를 쓰므로 주장 폴더마다 같은 result.json을 둔다
for cid in cfg["claims"]:
    os.makedirs(os.path.join(out_dir, cid), exist_ok=True)
    json.dump(res, open(os.path.join(out_dir, cid, "result.json"), "w"), indent=1)
if d < cfg["d"] or trials < cfg["trials"]:
    open(os.path.join(out_dir, "reduced.txt"), "w").write(
        f"reduced: d={d} (paper {cfg['d']}), trials={trials} (paper {cfg['trials']})\n")
