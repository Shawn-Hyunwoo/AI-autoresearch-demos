```json
{
  "sota_baselines": [
    {
      "id": "BASE_1",
      "name": "Trace 무관 최적 상계 (Specht 비율 상계 log S(M/m))",
      "kind": "classical",
      "source": "Specht (1960); Simic (2009); Furuichi, Yanagi, Moradi (2023, doi:10.7153/jmi-2023-17-30, arXiv:2110.06493)"
    },
    {
      "id": "BASE_2",
      "name": "1차 모멘트(trace) 최적 상계 (B_mu)",
      "kind": "classical",
      "source": "Lah-Ribaric (1973); Denuit, Lefevre, Shaked (1998); Krnic, Mikic, Pecaric (2016)"
    },
    {
      "id": "BASE_3",
      "name": "2차 모멘트 연속 최적 상계 (B_v, Bai-Golub / Gauss-Radau 상계)",
      "kind": "classical",
      "source": "Bai-Golub (1997); Denuit, Lefevre, Shaked (1998); Timpanaro (2021, arXiv:2102.12352); van Eekelen et al. (2023, arXiv:2310.09995); Sao (2026, arXiv:2601.12612)"
    },
    {
      "id": "BASE_4",
      "name": "유한 차원 n 양수 조건(구간 제약 없음) 2차 모멘트 최적 상계",
      "kind": "classical",
      "source": "Rodin (2017, arXiv:1409.0162, Theorem 1)"
    },
    {
      "id": "BASE_5",
      "name": "분산 선형 상하계 (h(m; mu)v)",
      "kind": "classical",
      "source": "Liao-Berg (2019, arXiv:1707.08644); Gao, Sitharam, Roitberg (2019, arXiv:1712.05267)"
    }
  ],
  "selected_candidates": [
    {
      "id": "D2_A",
      "title": "구간 [m, M] 제약 하 유한 차원 n 2차 모멘트 정밀 양자화 양측 경계 및 O(1/n) 양자화 격차 정리",
      "mechanism": "임의의 세 좌표의 합과 제곱합을 고정한 채 Vieta 3차 다항식 곡선의 근 이동으로 곱을 엄밀 감소시켜 모든 비극단 배치를 배제하고 전역 극값 스펙트럼을 (m을 k개, a_k를 1개, b_k를 n-1-k개) 형태로 유일 축약한다. 2차 모멘트 인수분해로 정수 중복도 k = floor(np)의 유일성과 분산 최댓값 단조성을 통한 상한 b_k <= M 자동 충족을 증명하고, 역방향 적용으로 정확 하계와 O(1/n) 양자화 격차의 선도 급수 계수까지 폐형식으로 도출한다.",
      "pilot_setup": "numpy와 scipy.optimize만 사용해 CPU에서 수 초 내로 n in {4, 8, 16, 32, 64}에 대해 4대 검증 범주(extreme, singular, equality, typical) 스펙트럼을 각 수천 건 생성한다. 실제 갭과 경계를 -mean(log1p((lam - mu)/mu)) 형태로 계산해 상계 B_{n,v}^{exact}, 하계 B_{n,v}^{low}(특히 m 경계 쪽), b_k <= M 자동 충족 여부, SLSQP 수치 최적화 대비 위반 건수(0건 요구), 차원 배증(n = 8, 16, 32, 64) 시 max B_{n,v}^{exact}/G(A) 유계성, 그리고 n(B_v - B_{n,v}^{exact})의 이론 급수 일치를 검증한다.",
      "kill_if": "수치 허용오차(1e-11)를 넘어 G(A) > B_{n,v}^{exact}, G(A) < B_{n,v}^{low}, 또는 실현 가능 스펙트럼에서 b_k > M인 반례가 1건이라도 발견되면 즉시 폐기한다. 핵심 반증 대조군은 np가 반정수(k + 0.5) 근처이고 v가 이산 실현 가능 최댓값 v_max(n, m, M, mu)에 근접한 경계 스펙트럼, 하계의 m 경계 쪽 극단 스펙트럼, 그리고 SLSQP 수치 최적화로 찾은 최악 스펙트럼이다.",
      "rank_reason": "계획서의 1차 및 연속 2차 모멘트 정리는 이미 증명되었으므로 추가 가정 없이 원래 조건(n, m, M, mu, v)만으로 문헌 조사의 핵심 열린 영역(np 비정수 및 구간 제약)을 단일 폐형식, 양측 경계, O(1/n) 선도 급수로 완전히 해결하고 D1_B를 엄밀 포괄하는 본 후보를 1순위로 둔다."
    },
    {
      "id": "D2_C",
      "title": "랭크-r 특이 이상치 분리를 통한 구간 이동 Hermite 쌍대 2차 모멘트 상계 정리",
      "mechanism": "벌크 하한 m_bulk와 내부 접점 b_opt에서 log x에 접하는 2차 Hermite 다항식 H(x)를 구성하면 오차 함수 Delta(x) = log x - H(x)의 3계 도함수가 양수이므로 [m_bulk, infinity)에서 Delta(x) >= 0이고 [m, m_bulk]에서 전역 최솟값이 x = m에서 발생한다. 최대 r개 이상치에 Delta(m), 나머지 벌크에 0을 적용해 평균하면 alpha H(m) 항이 정확히 소거되어 3차 모멘트 없이 폐형식 3점 상계를 얻고 m -> 0+ 특이 극한 붕괴를 해소한다.",
      "pilot_setup": "n in {8, 16, 32, 64}, r in {1, 2, floor(n/8)}, 벌크 [m_bulk, M] = [0.5, 5.0], 이상치 하한 m in {1e-1, 1e-3, 1e-6, 1e-9}의 스파이크 스펙트럼으로 4대 범주(extreme, singular, equality, typical)를 구성한다. 반례 0건, B_{r, m_bulk, v}/B_v 단축 배수, n 배증 시 B_{r, m_bulk, v}/G(A) 유계성, 그리고 타이트/느슨한 m 케이스와 alpha -> p^- 경계 안정성을 점검한다.",
      "kill_if": "lambda_{r+1} >= m_bulk를 만족하는 스펙트럼에서 G(A) > B_{r, m_bulk, v} + 1e-11인 반례가 1건이라도 나오거나, m = 1e-6, r = 1, n = 64 스파이크 대조군에서 B_{r, m_bulk, v}가 B_v 대비 유의미한(2배 이상) 개선을 못 보이면 즉시 폐기한다. 핵심 반증 대조군은 lambda_1, ..., lambda_r가 (m, m_bulk) 내부에 놓이고 벌크 분산이 큰 스펙트럼 및 alpha = p - 1e-8 근방 스펙트럼이다.",
      "rank_reason": "추가 가정(lambda_{r+1} >= m_bulk)이 필요하고 등호가 연속 완화 정수 조건에 묶여 1순위 D2_A보다 제약적이지만, 구간 이동 Hermite 쌍대 인증서라는 독창적 기법으로 B_v의 치명적 실패 모드인 m -> 0+ 소수 특이 이상치 발산을 근본 해결하며 D2_B보다 증명 깊이가 높아 2순위로 둔다."
    },
    {
      "id": "D2_B",
      "title": "대척 고유값 쌍 분산 분해와 유한 차원 n 스펙트럼 대칭(및 준대칭) 2차 모멘트 정교화 정리",
      "mechanism": "대척 고유값 쌍의 평행사변형 직교 분산 분해(v = v_mid + v_spread)와 2차 접기 변환 y_j = delta_j^2을 결합해 대칭 스펙트럼의 로그행렬식 갭을 [0, R^2] 위 분리 가능한 엄밀 볼록 함수 합으로 환원한다. 단일 합 다면체 극점화와 Jensen 부등식으로 홀짝 차원을 모두 포함한 정확 양측 경계, B_v의 엄밀 오목성 기반 엄밀 개선, 조건수 로그 차수 O(log(mu/m))의 차원 무관 비율 상계, 그리고 epsilon-준대칭 확장을 도출한다.",
      "pilot_setup": "홀수와 짝수 차원 n in {7, 8, 15, 16, 31, 32, 63, 64}에서 대칭 및 epsilon-준대칭 스펙트럼을 4대 범주(extreme, singular, equality, typical)로 생성한다. 1 - R^2/mu^2는 ((mu - R)(mu + R))/mu^2 인수분해와 log1p로 계산해 반례 0건, 홀짝 차원 비교, B_{n,sym}^{exact}/B_v 개선 비율, 그리고 B_sym/G(A)의 (mu^2/R^2) log(mu^2/(mu^2 - R^2)) 상계 충족 여부를 검증한다.",
      "kill_if": "대칭 스펙트럼에서 G(A) > B_{n,sym}^{exact} 또는 epsilon-준대칭 스펙트럼에서 확장 상계 위반이 허용오차(1e-11) 이상 1건이라도 발생하거나, m -> 0+에서 B_sym/G(A)가 (mu^2/R^2) log(mu^2/(mu^2 - R^2))를 초과하면 즉시 폐기한다. 핵심 반증 대조군은 홀수 n에서 v -> ((n-1)/n) R^2인 경계 대칭 스펙트럼, M - mu << mu - m인 우측 절단 대칭 스펙트럼, 그리고 epsilon이 mu - m에 가까운 강비대칭 준대칭 스펙트럼이다.",
      "rank_reason": "계획서 2절이 허용한 스펙트럼 대칭성 제약과 문헌 조사의 두 번째 열린 문제에 정확히 부합하고 D1_C의 홀수 차원 하한 오류를 바로잡았으나, 증명이 상대적으로 초등적이고 비평자가 지적한 일부 과장 표현 교정 및 B_v 엄밀 오목성 보충이 필요해 3순위로 둔다."
    }
  ],
  "dropped_candidates": [
    {
      "id": "D1_B",
      "title": "평균, 분산, 구간 제약 아래 유한 n 정확 최댓값: 극값 스펙트럼 구조 정리",
      "reason": "토론 1에서 accept 판정을 받았으나 대상 문제가 1순위 후보 D2_A와 완전히 중복된다. D1_B는 KKT 조건으로 극값 후보를 O(n^2) 유한 족 열거로 축약하고 O(1/n) 수렴률을 미증명 추측으로 남긴 반면, D2_A는 k = floor(np) 유일성과 단일 폐형식, 자동 실현 가능성, 유한 차원 정확 하계, 그리고 O(1/n) 양자화 격차 선도 급수 계수까지 모두 닫힌 형태로 해결하는 엄밀 상위 호환이므로 중복 제거를 위해 제외했다."
    },
    {
      "id": "D1_A",
      "title": "trace 상계 B_mu의 유한 n 정확판",
      "reason": "토론 1에서 reject 판정을 받았다. 유한 차원 정확 공식과 끝점 배치가 Binding-Hoskins-Ponzo (1972) 부록에 이미 존재해 신규성이 부족하며, 거의 상수인 스펙트럼에서 G -> 0인 동안 상계는 양의 상수로 남아 상계 대 실제값 비율이 고정 차원에서도 발산한다."
    },
    {
      "id": "D1_C",
      "title": "대칭 스펙트럼(lambda_i + lambda_{n+1-i} = 2mu) 아래 양쪽 정확 상하계",
      "reason": "토론 1에서 reject 판정을 받았다. 유한 차원 정확 상계가 기존 곱 최소화 정리의 직접 적용에 그치고 홀수 차원에서 하한과 등호 조건이 틀렸으며(중앙 고정점 누락), 이 문제를 오류 없이 직교 분해와 준대칭 확장까지 완성한 D2_B가 선정되어 중복 및 열위이다."
    },
    {
      "id": "D2_D",
      "title": "가우시안 다중정보량(Hadamard 상관 백색화) 직교 분산 분해 2차 모멘트 상계 정리",
      "reason": "토론 2에서 reject 판정을 받았다. Hadamard 항등식에 기존 B_v를 상관행렬에 그대로 적용한 것뿐이라 정리 내용이 얇고 최소 포락선 때문에 개선이 정의상 자명하며, 기저 의존 경계(행렬 원소 입력 요구)라 연구 계획서의 스펙트럼 틀과 평가 계약 밖이다."
    }
  ]
}
```
