# Hutch++ 6.1절(그림 1) 합성 실험, 시도 2: hutchpp_synthetic.py와 같은 추정기를 고유기저에서 계산해 논문의 200회 반복을 돌린다.
# A = Q^T Λ Q 이므로 ±1 벡터 X에 대해 X^T A X = (QX)^T Λ (QX). Q X 한 번이면 모든 c를 대각 곱으로 처리한다(근사 아님, 결합 순서만 다름).
# 빠진 설정 선택: 한 시행 안에서 m 격자의 모든 m이 같은 무작위 벡터의 앞쪽 열을 공유한다(m_max용으로 한 번 뽑음).
# 실행: python src/hutchpp_synthetic_eig.py <config.json> <result_dir> [d] [trials] [claim ids,...]   (시드: AR_SEED)
import json
import os
import sys
import time

import numpy as np

# 문제 정의
cfg = json.load(open(sys.argv[1]))
out_dir = sys.argv[2]
d = int(sys.argv[3]) if len(sys.argv) > 3 else cfg["d"]
trials = int(sys.argv[4]) if len(sys.argv) > 4 else cfg["trials"]
claims = sys.argv[5].split(",") if len(sys.argv) > 5 else cfg["claims"]
seed = int(os.environ.get("AR_SEED", "0"))
m_grid = cfg["m_grid"]
cs = cfg["c_values"]
c1, c2, c3 = cfg["na_constants"]
M = max(m_grid)
nH, nP = M, M // 3                                            # Hutchinson 열 수, Hutch++의 S·G 열 수
nS, nR, nG = round(c1 * M), round(c2 * M), round(c3 * M)      # NA-Hutch++ 열 수 (S: c1 m, R: c2 m, G: c3 m)

# 행렬 구성: 1회차와 같은 고정 시드 Q (가우시안 행렬의 QR), 모든 c에 공유
t0 = time.perf_counter()
Q = np.linalg.qr(np.random.default_rng(cfg["q_seed"]).standard_normal((d, d)))[0]
t_q = time.perf_counter() - t0
lams = {c: np.arange(1, d + 1, dtype=np.float64) ** (-float(c)) for c in cs}
trs = {c: float(lams[c].sum()) for c in cs}

rng = np.random.default_rng(seed)
methods = ["hutchinson", "hutchpp", "nahutchpp"]
err = {k: {c: np.zeros((trials, len(m_grid))) for c in cs} for k in methods}
t0 = time.perf_counter()
for t in range(trials):
    # 세 방법은 서로 독립인 ±1 벡터를 쓴다. 한 번의 Q 곱으로 모두 고유기저로 옮긴다
    X = rng.choice([-1.0, 1.0], size=(d, nH + 2 * nP + nS + nR + nG))
    Y = Q @ X
    YH = Y[:, :nH]
    YS, YG = Y[:, nH:nH + nP], Y[:, nH + nP:nH + 2 * nP]
    o = nH + 2 * nP
    ZS, ZR, ZG = Y[:, o:o + nS], Y[:, o + nS:o + nS + nR], Y[:, o + nS + nR:]
    for c in cs:
        lam, tr = lams[c], trs[c]
        # Hutchinson: 열마다 x^T A x, m개 평균
        qf = np.cumsum(np.sum(lam[:, None] * YH * YH, axis=0))
        # Hutch++: U = orth(Λ YS)는 orth(AS)의 고유기저 표현. 앞 k열 QR = 전체 QR의 앞 k열(같은 부분공간)
        U = np.linalg.qr(lam[:, None] * YS, mode="reduced")[0]
        uAu = np.cumsum(np.sum(lam[:, None] * U * U, axis=0))
        # NA-Hutch++: S^T A R, (AS)^T (AR), G^T A R, (AS)^T G, diag(G^T A G)를 m_max 크기로 한 번에 만든다
        LR = lam[:, None] * ZR
        SZ, WZ, GZ = ZS.T @ LR, (lam[:, None] * ZS).T @ LR, ZG.T @ LR
        WG = (lam[:, None] * ZS).T @ ZG
        gAg = np.cumsum(np.sum(lam[:, None] * ZG * ZG, axis=0))
        for j, m in enumerate(m_grid):
            err[methods[0]][c][t, j] = abs(qf[m - 1] / m - tr) / tr
            k = m // 3
            Uk, Gk = U[:, :k], YG[:, :k]
            Gp = Gk - Uk @ (Uk.T @ Gk)
            est = uAu[k - 1] + np.sum(lam[:, None] * Gp * Gp) / k
            err[methods[1]][c][t, j] = abs(est - tr) / tr
            s, r, g = round(c1 * m), round(c2 * m), round(c3 * m)
            P = np.linalg.pinv(SZ[:s, :r])
            low = np.trace(P @ WZ[:s, :r])
            est = low + (gAg[g - 1] - np.trace(GZ[:g, :r] @ P @ WG[:s, :g])) / g
            err[methods[2]][c][t, j] = abs(est - tr) / tr
    if t % 20 == 0:
        print(f"trial {t}/{trials} {time.perf_counter() - t0:.1f}s", flush=True)
t_run = time.perf_counter() - t0

# 결과 저장: hutchpp_synthetic.py와 같은 키. matvec 수는 추정기 하나가 m에서 쓰는 질의 수(= m)
res = {"d": d, "trials": trials, "seed": seed, "m_grid": m_grid, "c_values": cs,
       "rand_shared_across_m": True, "basis": "eigen (Q X once, exact)",
       "fro_over_tr": {str(c): float(np.sqrt(np.sum(lams[c] ** 2)) / trs[c]) for c in cs},
       "true_trace": {str(c): trs[c] for c in cs},
       "median": {k: {str(c): np.median(err[k][c], axis=0).tolist() for c in cs} for k in methods},
       "q25": {k: {str(c): np.percentile(err[k][c], 25, axis=0).tolist() for c in cs} for k in methods},
       "q75": {k: {str(c): np.percentile(err[k][c], 75, axis=0).tolist() for c in cs} for k in methods},
       "matvecs": {k: {str(c): [m // 3 * 3 if k == "hutchpp" else round(c1 * m) + round(c2 * m) + round(c3 * m) if k == "nahutchpp" else m
                                for m in m_grid] for c in cs} for k in methods},
       "time_sec": {"build_q": t_q, "trials": t_run}}
for k in methods:
    for c in cs:
        print(f"c={c} {k}: median m={m_grid[0]} {res['median'][k][str(c)][0]:.3e}, m={m_grid[-1]} {res['median'][k][str(c)][-1]:.3e}")
for cid in claims:
    os.makedirs(os.path.join(out_dir, cid), exist_ok=True)
    json.dump(res, open(os.path.join(out_dir, cid, "result.json"), "w"), indent=1)
    if d < cfg["d"] or trials < cfg["trials"]:
        open(os.path.join(out_dir, cid, "reduced.txt"), "w").write(
            f"reduced: d={d} (paper {cfg['d']}), trials={trials} (paper {cfg['trials']})\n")
