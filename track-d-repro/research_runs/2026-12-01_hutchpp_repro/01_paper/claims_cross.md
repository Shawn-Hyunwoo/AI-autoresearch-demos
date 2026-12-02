[paper.txt](file://<repo>/research_runs/2026-12-01_hutchpp_repro/01_paper/paper.txt)와 [hutchpp_2010.09649.pdf](file://<repo>/.ar_refs/paper/hutchpp_2010.09649.pdf)(2쪽 Algorithm 1, 7쪽 Algorithm 2, 11~12쪽 6.1절 및 그림 1)을 대조해 앞 목록을 검증했다. 연구 계획서 범위(6.1절 합성 행렬, 그림 1의 Hutchinson, Hutch++, NA-Hutch++ 비교) 안에서 누락되거나 근거 없는 주장은 없었으며, 그림 1 재판독 결과에 따라 수치와 경향 서술을 일부 보정했다.

주요 수정 사항:
- C2: 그림 1(a)에서 `m=10`부터 이미 중앙값 기준 `Hutch++ < NA-Hutch++ < Hutchinson` 순서가 성립하므로 `m>=20` 제한을 수정했다. `m=1000`에서 Hutch++는 `1e-5` 미만(약 `4e-6`), Hutchinson은 약 `2e-2`로 보정하고, 상대오차 정의 `|t - tr(A)| / tr(A)`를 설정에 명시했다.
- C3: 그림 1(b)의 `m=1000` 격차가 2자릿수 이상(약 250배)임을 반영해 표현을 보정했다.
- C4: 그림 1(c)의 `m=10`에서 NA-Hutch++가 Hutchinson보다 약간 높게 시작해 `m≈15~20` 이후 역전되며, `m=1000`에서는 Hutch++가 약 1자릿수(약 13배), NA-Hutch++가 약 5~6배 낮음을 구분해 적었다.
- C5: 그림 1(d)의 `m=10`에서 NA-Hutch++가 `1.2e-2` 수준이므로 오차 크기 범위를 전 구간 `1e-2~1e-4`(`m=1000`에서 `1e-4` 수준)로 보정했다.
- C6: 누락되어 있던 NA-Hutch++의 그림 1 판독 기울기(`c=2` 약 -1.9, `c=1.5` 약 -1.4, `c=1` 약 -0.9~-1.0, `c=0.5` 약 -0.6)를 추가하고, 본문의 `γ=1`이 최악 경우 상계 `O(m^-1)` 기대치임을 명확히 했다.
- C7: 그림 1(c)(d)의 작은 `m` 구간에서 `NA/Hutch++` 비율이 약 1.4~1.8배임을 반영해 전체 비율 범위를 약 1.5~3배로 넓혔다.
- C8: 그림 1 재판독 수치(`c=2` Hutchinson 약 `2e-2`, `c=1.5` 오차비 약 `2.5e2`, `c=0.5` 오차비 약 `1.3`)를 보정하고 `Hutchinson/NA-Hutch++`의 단조 증가 경향도 함께 적었다.

```json
{
 "claims": [
  {
   "id": "C1",
   "where": "6.1절 본문, 11쪽",
   "claim": "d=5000 거듭제곱 스펙트럼 행렬에서 ‖A‖_F/tr(A)는 c=2일 때 0.63, c=0.5일 때 0.02이다",
   "paper_value": "c=2: 0.63, c=0.5: 0.02",
   "trend": "결정적 계산이므로 두 값이 소수 둘째 자리까지 일치한다",
   "settings": "Λ_ii=i^-c (i=1..5000), A=Q^T Λ Q (Q는 5000x5000 직교행렬)",
   "missing": [],
   "cost": "무시할 수준 (길이 5000 벡터 합 두 번)",
   "note": "검산 일치: c=2에서 약 0.6325(0.63), c=0.5에서 약 0.0215(0.02)"
  },
  {
   "id": "C2",
   "where": "그림 1(a), 12쪽 (c=2, 빠른 감쇠)",
   "claim": "c=2에서 Hutch++ < NA-Hutch++ < Hutchinson 순으로 상대오차가 작고, m=1000에서 Hutch++는 Hutchinson보다 3자릿수 이상 작다",
   "paper_value": "그림 판독 근사(로그축, 약 2배 오차), 200회 중앙값. m=10: Hutchinson≈1.5e-1, NA≈8e-2, Hutch++≈3e-2. m=1000: Hutchinson≈2e-2, NA≈1.2e-5~1.5e-5, Hutch++≈4e-6. 음영은 25/75 백분위",
   "trend": "전체 m 구간(10~1000)에서 중앙값 기준 Hutch++ < NA-Hutch++ < Hutchinson. m=1000에서 Hutch++는 1e-6~1e-5 구간(약 4e-6), NA-Hutch++는 1e-5 수준, Hutchinson은 1e-2 수준",
   "settings": "d=5000, Λ_ii=i^-2, 가우시안 행렬을 직교화해 Q를 만들고 A=Q^T Λ Q. 상대오차 |t-tr(A)|/tr(A). 세 방법 모두 {+1, -1} 무작위 벡터. Hutch++(Algorithm 1)는 S, Q, G에 m/3씩 배분. NA-Hutch++(Algorithm 2)는 c1=c3=1/4, c2=1/2. 200회 반복, 중앙값과 25/75 백분위. m은 10~1000",
   "missing": [
    "m 격자(점 개수와 간격)",
    "m이 3이나 4로 나누어떨어지지 않을 때 열 수 반올림 규칙",
    "반복마다 Q(A)를 새로 생성하는지 1회 고정하는지",
    "난수 시드 및 m 간 난수 독립/공유 여부",
    "NA-Hutch++ 의사역행렬 허용오차",
    "Hutch++의 QR 방식(경제형 QR 가정)"
   ],
   "cost": "밀집 d x d 행렬-벡터 곱 2 d^2 m flop 규모. m 격자 약 20점이면 방법당 1회 반복에 약 2e11 flop, 200회 x 3방법이면 c 하나에 약 1e14 flop로 CPU에서 십수~수십 분 추정. Q를 반복마다 새로 만들면 5000x5000 QR 200회 추가",
   "note": "수정: 그림 1(a) 재판독 결과 m=10부터 Hutch++<NA<Hutchinson 순서가 성립하며 m=1000에서 Hutch++는 4e-6(1e-5 미만), Hutchinson은 2e-2 수준으로 보정; ±1 벡터를 대각행렬 Λ에 직접 적용하면 Hutchinson 오차가 0이 되므로 회전 불변성 축약은 가우시안 벡터로 바꿀 때만 가능"
  },
  {
   "id": "C3",
   "where": "그림 1(b), 12쪽 (c=1.5, 중간 감쇠)",
   "claim": "c=1.5에서도 전 구간에서 Hutch++ < NA-Hutch++ < Hutchinson이고 m=1000에서 Hutch++는 Hutchinson보다 2자릿수 이상 작다",
   "paper_value": "그림 판독 근사(약 2배 오차). m=10: Hutchinson≈1.2e-1, NA≈8e-2, Hutch++≈4e-2. m=1000: Hutchinson≈1.2e-2, NA≈1.2e-4, Hutch++≈4e-5~5e-5",
   "trend": "전체 m 구간(10~1000)에서 Hutch++ < NA-Hutch++ < Hutchinson. m=1000에서 Hutch++는 4e-5~5e-5, NA-Hutch++는 1e-4 수준, Hutchinson은 1e-2 수준",
   "settings": "C2와 같고 c=1.5",
   "missing": [
    "C2와 같음"
   ],
   "cost": "C2와 같음(c 하나분)",
   "note": "수정: 그림 1(b) 재판독 결과 m=1000에서 Hutchinson/Hutch++ 격차가 2자릿수 이상(약 250배)임을 반영해 표현 보정"
  },
  {
   "id": "C4",
   "where": "그림 1(c), 12쪽 (c=1, 느린 감쇠)",
   "claim": "c=1에서 작은 m에서는 세 방법이 비슷하고, m이 커질수록 Hutch++는 Hutchinson보다 약 1자릿수, NA-Hutch++는 수 배 낮아진다",
   "paper_value": "그림 판독 근사(약 2배 오차). m=10: Hutchinson≈4.5e-2, Hutch++≈3.5e-2, NA≈5e-2~6e-2. m=1000: Hutchinson≈4e-3, NA≈7e-4, Hutch++≈3e-4",
   "trend": "m=10에서는 세 방법이 2배 이내(NA가 Hutchinson보다 약간 높음). m≈15~20 이후 Hutch++ < NA-Hutch++ < Hutchinson 순서로 벌어지며, m=1000에서 Hutch++는 3e-4(1e-4 수준), NA는 7e-4, Hutchinson은 4e-3(1e-3 수준)",
   "settings": "C2와 같고 c=1",
   "missing": [
    "C2와 같음"
   ],
   "cost": "C2와 같음(c 하나분)",
   "note": "수정: 그림 1(c) 재판독 결과 m=10에서 NA가 Hutchinson보다 약간 높다가 m≈15~20 이후 역전되며, m=1000에서 Hutch++는 약 1자릿수(약 13배), NA는 약 5~6배 낮음을 명시"
  },
  {
   "id": "C5",
   "where": "그림 1(d), 12쪽 (c=0.5, 매우 느린 감쇠); 6.1절 본문 11쪽",
   "claim": "c=0.5에서 Hutch++와 NA-Hutch++는 Hutchinson보다 본질적으로 나쁘지 않으며, 작은 m에서는 Hutchinson이 조금 낫고 큰 m에서는 Hutch++가 조금 낫다",
   "paper_value": "그림 판독 근사(약 2배 오차). m=10: Hutchinson≈4.5e-3~5e-3, Hutch++≈7.5e-3~8e-3, NA≈1.2e-2. m=1000: Hutchinson≈4.5e-4~5e-4, Hutch++≈3.5e-4~4e-4, NA≈7.5e-4~8e-4. Hutchinson과 Hutch++ 교차점 m≈200~350",
   "trend": "작은 m에서 Hutchinson < Hutch++ < NA-Hutch++. m≈200~350 부근에서 Hutchinson과 Hutch++가 교차해 m=1000에서는 Hutch++가 약간 낮다. NA는 전 구간에서 Hutchinson보다 높지만 2~3배 이내. 전 구간 1e-2~1e-4이며 m=1000에서 모두 1e-4 수준",
   "settings": "C2와 같고 c=0.5",
   "missing": [
    "C2와 같음"
   ],
   "cost": "C2와 같음(c 하나분)",
   "note": "수정: m=10에서 NA가 1.2e-2 수준이므로 오차 크기 범위를 전 구간 1e-2~1e-4(m=1000에서 1e-4 수준)로 보정하고 본문 서술이 NA-Hutch++도 포함함을 반영(교차점은 판독 불확실성이 커 대략적 범위로 판정)"
  },
  {
   "id": "C6",
   "where": "6.1절 본문, 11쪽; 그림 1(a)~(d), 12쪽",
   "claim": "상대오차는 로그-로그 그래프에서 직선 형태로 m^-γ에 비례해 줄며, 본문 기대 상계는 Hutchinson γ=1/2, Hutch++와 NA-Hutch++ γ=1이다",
   "paper_value": "본문: ε=O(m^-γ), γ=1/2(Hutchinson), γ=1(Hutch++, NA-Hutch++). 그림 판독 기울기(±0.2): Hutchinson은 모든 c에서 약 -0.45~-0.5; Hutch++는 c=2 약 -1.9, c=1.5 약 -1.4, c=1 약 -1.0, c=0.5 약 -0.7; NA-Hutch++는 c=2 약 -1.9, c=1.5 약 -1.4, c=1 약 -0.9~-1.0, c=0.5 약 -0.6",
   "trend": "로그-로그 그래프에서 세 방법 모두 대략 직선. Hutchinson 기울기는 c와 무관하게 약 -0.5. Hutch++와 NA-Hutch++ 기울기는 모든 c에서 Hutchinson보다 가파르고 c>=1에서 약 -1 이하이며, c가 클수록 더 가파르다",
   "settings": "C2~C5와 같음",
   "missing": [
    "기울기 적합 방식(적합할 m 구간, 중앙값의 log-log 선형회귀 등)",
    "C2와 같음"
   ],
   "cost": "C2~C5 결과를 재사용하므로 추가 비용 없음",
   "note": "수정: 그림 1(a)~(d)에서 NA-Hutch++의 실제 기울기(c=2:-1.9, c=1.5:-1.4, c=1:-0.9~-1.0, c=0.5:-0.6)를 추가하고 본문의 γ=1이 최악 경우 상계 O(m^-1) 기대치임을 명확화"
  },
  {
   "id": "C7",
   "where": "6.1절 본문 11쪽('consistently better'); 3.1절 7쪽; 그림 1(a)~(d), 12쪽",
   "claim": "적응형 Hutch++가 비적응형 NA-Hutch++보다 일관되게 상대오차가 작다",
   "paper_value": "경향만 (그림 판독 기준 NA/Hutch++ 비율 약 1.5~3배)",
   "trend": "네 c 모두, 전체 m 구간(10~1000)에서 Hutch++ 중앙값 < NA-Hutch++ 중앙값이며 비율은 약 1.5~3배 수준",
   "settings": "NA-Hutch++는 c1=c3=1/4, c2=1/2. 나머지는 C2와 같음",
   "missing": [
    "C2와 같음"
   ],
   "cost": "C2~C5 결과를 재사용",
   "note": "수정: 그림 1(c)(d)의 작은 m 구간에서 NA/Hutch++ 비율이 약 1.4~1.8배임을 반영해 비율 범위를 약 1.5~3배로 보정"
  },
  {
   "id": "C8",
   "where": "6.1절 본문 11쪽(Lemma 2 서술, 스펙트럼 민감도); 그림 1(a)~(d), 12쪽 비교",
   "claim": "c가 클수록 Hutch++(및 NA-Hutch++)의 Hutchinson 대비 이득이 커지고, Hutchinson의 상대오차는 c가 작을수록(‖A‖_F/tr(A)가 작을수록) 작아진다",
   "paper_value": "경향만. 그림 판독으로 m=1000에서 Hutchinson/Hutch++ 오차비는 c=2 약 5e3, c=1.5 약 2.5e2, c=1 약 13, c=0.5 약 1.3. Hutchinson/NA 오차비는 c=2 약 1.5e3, c=1.5 약 1e2, c=1 약 6, c=0.5 약 0.6. Hutchinson 오차는 c=2 약 2e-2, c=1.5 약 1.2e-2, c=1 약 4e-3, c=0.5 약 4.5e-4~5e-4",
   "trend": "m을 고정했을 때 오차비 Hutchinson/Hutch++와 Hutchinson/NA-Hutch++는 c가 커질수록 단조 증가. Hutchinson 상대오차는 c가 작아질수록 단조 감소",
   "settings": "C2~C5와 같음",
   "missing": [
    "C2와 같음"
   ],
   "cost": "C2~C5 결과를 재사용",
   "note": "수정: 그림 1 재판독 수치(c=2 Hutchinson≈2e-2, c=1.5 오차비≈2.5e2, c=0.5 오차비≈1.3) 보정 및 NA-Hutch++ 대비 단조 경향 병기; Subspace Projection과 6.2절 실데이터는 연구 계획서 범위 밖이라 제외"
  }
 ]
}
```
