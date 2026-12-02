# 사용: python metrics.py <claim_dir> <주장 id>. <claim_dir>/result.json만 읽고 주장별 판정 JSON 한 줄을 낸다.
import json, math, os, sys
import numpy as np

R, CID = sys.argv[1], sys.argv[2]
H, P, N = "hutchinson", "hutchpp", "nahutchpp"
CS = ["2.0", "1.5", "1.0", "0.5"]
# 기준: 01_claims_selected.json의 그림 1 판독값(격자 최소 m≈10, 최대 m≈1000의 중앙 상대오차)과 기울기
LO = {"2.0": {H: 1.5e-1, N: 8e-2, P: 3e-2}, "1.5": {H: 1.2e-1, N: 8e-2, P: 4e-2},
      "1.0": {H: 4.5e-2, N: 5.5e-2, P: 3.5e-2}, "0.5": {H: 4.75e-3, N: 1.2e-2, P: 7.75e-3}}
HI = {"2.0": {H: 2e-2, N: 1.35e-5, P: 4e-6}, "1.5": {H: 1.2e-2, N: 1.2e-4, P: 4.5e-5}, "1.0": {H: 4e-3, N: 7e-4, P: 3e-4}, "0.5": {H: 4.75e-4, N: 7.75e-4, P: 3.75e-4}}
SL = {H: dict.fromkeys(CS, -0.475), P: dict(zip(CS, [-1.9, -1.4, -1.0, -0.7])), N: dict(zip(CS, [-1.9, -1.4, -0.95, -0.6]))}
RATIO = {"2.0": 5e3, "1.5": 2.5e2, "1.0": 13, "0.5": 1.3}  # C8: m=1000에서 Hutchinson/Hutch++ 오차비
PAPER = {"C1": "c=2: 0.63, c=0.5: 0.02", "C2": "m=1000: H 2e-2, NA 1.35e-5, H++ 4e-6", "C3": "m=1000: H 1.2e-2, NA 1.2e-4, H++ 4.5e-5", "C4": "m=1000: H 4e-3, NA 7e-4, H++ 3e-4",
         "C5": "m=1000: H 4.75e-4, NA 7.75e-4, H++ 3.75e-4",
         "C6": "Hutch++ 기울기 c=2,1.5,1,0.5: -1.9,-1.4,-1.0,-0.7; Hutchinson 약 -0.475", "C7": "NA/Hutch++ 비 약 1.5~3배",
         "C8": "m=1000 Hutchinson/Hutch++ 비 c=2,1.5,1,0.5: 5e3,2.5e2,13,1.3"}

def out(g, why, prim=None, t=False, s=False, note=""):
    print(json.dumps({"guard_pass": g, "guard_reason": why, "primary_metric": prim, "paper_value": PAPER.get(CID, ""),
                      "trend_ok": bool(t), "scale_ok": bool(s), "note": note}, ensure_ascii=False)); sys.exit(0)

# guard: 결과 파일이 있고 JSON으로 읽힌다
try: res = json.load(open(os.path.join(R, "result.json")))
except Exception as e: out(False, f"결과 파일 없음 또는 손상: {e!r}")
try:
    m = np.array(res["m_grid"], float); M = {k: {c: np.array(res["median"][k][c], float) for c in CS} for k in (H, P, N)}
    allv = [np.array(res[q][k][c], float) for q in ("median", "q25", "q75") for k in M for c in CS] + [np.array([res["fro_over_tr"][c] for c in CS], float)]
    # guard: 세 방법이 m 격자의 각 m에서 시행당 정확히 m번 matvec을 썼다 (같은 질의 예산)
    same = all(np.array_equal(np.array(res["matvecs"][k][c], float), m) for k in M for c in CS)
except Exception as e: out(False, f"필수 키 누락 또는 형식 오류: {e!r}")
if not same: out(False, "matvec 수가 m 격자와 다르다 (질의 예산 불일치)")
# guard: 모든 상대오차(중앙값, 25/75 백분위)와 fro/tr이 유한한 양의 float64이고 길이가 격자와 같다
if not all(v.shape[-1] == len(m) for v in allv[:-1]) or not all(np.all(np.isfinite(v)) and np.all(v > 0) for v in allv):
    out(False, "상대오차에 NaN/inf/0 이하 값이 있거나 길이가 m 격자와 다르다")

near = lambda o, p, f=10.0: abs(math.log10(o / p)) < math.log10(f)  # scale 공통: 논문 값의 10배 이내(같은 자릿수 수준)
lo = {c: {k: M[k][c][0] for k in M} for c in CS}; hi = {c: {k: M[k][c][-1] for k in M} for c in CS}
order = lambda c: bool(np.all((M[P][c] < M[N][c]) & (M[N][c] < M[H][c])))  # 전 m에서 Hutch++ < NA < Hutchinson
both = lambda c: all(near(lo[c][k], LO[c][k]) and near(hi[c][k], HI[c][k]) for k in M)  # m 최소·최대 세 방법 모두 10배 이내
sl = {k: {c: float(np.polyfit(np.log10(m), np.log10(M[k][c]), 1)[0]) for c in CS} for k in M}  # 중앙값의 log-log 전 구간 회귀 기울기
fr, note = res["fro_over_tr"], f"d={res.get('d')} trials={res.get('trials')} m={int(m[0])}..{int(m[-1])}"
g = (True, "파일 있음, 값 유한, matvec 예산 일치")
# C1 trend: 반올림 둘째 자리가 c=2에서 0.63, c=0.5에서 0.02 / scale: 두 값 모두 10배 이내
if CID == "C1": out(*g, fr["2.0"], round(fr["2.0"], 2) == 0.63 and round(fr["0.5"], 2) == 0.02, near(fr["2.0"], .63) and near(fr["0.5"], .02), note + f" c=0.5: {fr['0.5']:.4f}")
# C2 trend: 전 m 순서 H++<NA<H 이고 m 최대에서 H/H++ >= 1000 / scale: c=2의 m 최소·최대 6개 값이 10배 이내
if CID == "C2": out(*g, hi["2.0"][P], order("2.0") and hi["2.0"][H] / hi["2.0"][P] >= 1e3, both("2.0"), note)
# C3 trend: 전 m 순서 H++<NA<H 이고 m 최대에서 H/H++ >= 100 / scale: c=1.5의 6개 값이 10배 이내
if CID == "C3": out(*g, hi["1.5"][P], order("1.5") and hi["1.5"][H] / hi["1.5"][P] >= 1e2, both("1.5"), note)
# C4 trend: m 최소에서 세 방법 max/min <= 2, m 최대에서 H++<NA<H, H/H++ >= 5, H/NA >= 2, H/H++가 m 최소보다 최대에서 크다 / scale: 6개 값 10배 이내
c = {"C4": "1.0", "C5": "0.5"}.get(CID, "1.0")
if CID == "C4": out(*g, hi[c][P], max(lo[c].values()) / min(lo[c].values()) <= 2 and hi[c][P] < hi[c][N] < hi[c][H] and hi[c][H] / hi[c][P] >= 5
                    and hi[c][H] / hi[c][N] >= 2 and hi[c][H] / hi[c][P] > lo[c][H] / lo[c][P], both(c), note)
# C5 trend: m 최소에서 H < H++, m 최대에서 H++ < H, 전 m에서 H++/H <= 3, NA/H <= 3 / scale: c=0.5의 6개 값 10배 이내
if CID == "C5": out(*g, hi[c][P] / hi[c][H], lo[c][H] < lo[c][P] and hi[c][P] < hi[c][H] and np.all(M[P][c] / M[H][c] <= 3)
                    and np.all(M[N][c] / M[H][c] <= 3), both(c), note + f" H++/H at m_max")
# C6 trend: H 기울기 모든 c에서 [-0.7,-0.3], H++·NA 기울기 < H 기울기, c>=1에서 H++·NA <= -0.8, c가 클수록 더 가파르다 / scale: 12개 기울기 모두 논문 판독값 ±0.3 이내
if CID == "C6": out(*g, sl[P]["1.0"], all(-0.7 <= sl[H][c] <= -0.3 and sl[P][c] < sl[H][c] and sl[N][c] < sl[H][c] for c in CS)
                    and all(sl[k][c] <= -0.8 for k in (P, N) for c in CS[:3]) and all(np.all(np.diff([sl[k][c] for c in CS]) > 0) for k in (P, N)), all(abs(sl[k][c] - SL[k][c]) <= 0.3 for k in M for c in CS), note + " slopes=" + json.dumps({k: {c: round(v, 2) for c, v in d.items()} for k, d in sl.items()}))
# C7 trend: 모든 c, 모든 m에서 H++ < NA / scale: NA/H++ 비의 기하평균이 [0.75, 6] (논문 1.5~3배를 판독오차 2배로 넓힘)
gm = float(np.exp(np.mean([np.log(M[N][c] / M[P][c]) for c in CS])))
if CID == "C7": out(*g, gm, all(np.all(M[P][c] < M[N][c]) for c in CS), 0.75 <= gm <= 6, note + " NA/H++ 기하평균")
# C8 trend: m 최대에서 H/H++, H/NA는 c 증가에 따라 단조 증가, Hutchinson 오차는 c 감소에 따라 단조 감소 / scale: H/H++ 비와 H 오차 8개가 10배 이내
rp, rn, eh = [[hi[c][H] / hi[c][k] for c in CS] for k in (P, N)] + [[hi[c][H] for c in CS]]
if CID == "C8": out(*g, rp[0], all(np.diff(rp) < 0) and all(np.diff(rn) < 0) and all(np.diff(eh) < 0),
                    all(near(rp[i], RATIO[c]) and near(eh[i], HI[c][H]) for i, c in enumerate(CS)), note + " H/H++ at c=2, m_max")
out(False, f"알 수 없는 주장 id: {CID}")
