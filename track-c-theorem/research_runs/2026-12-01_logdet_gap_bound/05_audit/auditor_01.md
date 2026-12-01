## 감사 개요

이 연구는 고유값이 구간 `[m, M]`에 놓이고 평균 `mu`와 분산 `v`가 주어진 대칭 양의 정부호 행렬(SPD 행렬, 모든 고유값이 양수인 대칭 행렬, 예: 대각 성분이 1과 4인 2차원 대각행렬)에서 로그행렬식 젠센 격차(Jensen gap, 고유값 산술평균의 로그에서 고유값 로그의 산술평균을 뺀 값, 예: 고유값 1과 4이면 `log(2.5) - 0.5*(log(1)+log(4)) = 0.2231`)의 유한 차원 정확 상계 `B_n`과 정확 하계 `B_n_low`를 증명하는 트랙 C 과제다. 핵심 원리는 합과 제곱합을 유지한 채 세 좌표를 3차 다항식의 근으로 보고 상수항을 미세하게 바꿔 곱을 엄격히 줄이는 연산으로 비극단 배치를 제거하고, 남는 유일 극값 스펙트럼의 중복도를 정수 바닥 함수로 결정하는 것이다.

원본 증명과 검증 스크립트, 제어기 실행 로그를 직접 대조한 결과, 정리 1과 정리 2 및 명제 3부터 명제 5의 본문 수식과 논리는 성립하며 수치 반례도 0건이다. 다만 최종 검증 스크립트의 차원 범위 축소와 판정 기준 불일치로 `tightness_ok`가 거짓으로 남았고, 선행연구 조사에서 극값 축약 원리와 직접 겹치는 문헌이 누락되었으며, 정리 요약의 오차 진술과 본문 손계산에 오류가 확인되었다.

## 항목별 감사 결과

### 1. 숨은 폭발 항, 느슨한 상한, 조건의 협소성
- 결론: 지수 폭발 항은 없고 조건도 계획서의 입력 `(n, m, M, mu, v)` 전체를 덮는다. 그러나 정리 2의 선도항 오차 상한은 하한 `m`이 작을 때 급격히 커져 무력화되고, 요약의 `1/n` 상한 문구는 거짓이며, 차원 `n`이 커지면 기존 연속 상계 `B_v` 대비 개선 폭이 `1/n` 속도로 줄어든다.
- 상세 원리와 수치:
  - 정리 2(iii)의 나머지 오차 상한은 `1.5 * (c / m)^2 / (n * j)`이며, `m`이 0에 가까워지면 `1 / m^2` 속도로 커진다. 본체인 양자화 격차 `B_v - B_n`은 `log(1 / m) / n` 수준으로만 커지므로 `m`이 작은 구간에서는 오차 상한이 본체보다 훨씬 커져 아무런 제약도 주지 못한다.
  - 요약에는 연속 상계와의 차이가 `1 / n` 이하로 줄어든다고 적었으나, 정리 2(ii)의 실제 상한은 `(1 - theta) * phi(u) / n`이다. 여기서 `phi(u) = log(b_inf / m) - 1 + m / b_inf`이므로 `b_inf / m`이 약 6.31을 넘으면 `phi(u) > 1`이 되어 `1 / n`을 초과한다. 실제 1라운드 로그의 `n = 8`, `m = 1e-90` 입력에서 `continuous = 32.318096864096596`, `upper = 25.92321508841756`으로 차이는 `6.3949`이며 `1 / 8 = 0.125`보다 훨씬 크다.
  - 느슨한 하한 `m`을 0으로 보내면 `mu^2 <= (n - 1) * v`인 경우 `B_n` 자체가 `(k_0 / n) * log(1 / m) + O(1)` 속도로 발산한다. 1라운드 로그의 `n = 64`, `m = 1e-90` 입력에서 실제값 `0.11836251665071423` 대비 상계 `32.381003524248435`(비율 `273.5748143967251`)가 관측된다. 이는 같은 입력만 쓰는 모든 유효 상계가 공유하는 한계다.
  - 고정 구간에서는 `n = 64` 복제 예시의 `B_64 = 0.14174933929113243`이 연속 상계 `B_v = 0.14230821480748193` 대비 `0.39%` 작아 큰 차원에서는 기존 연속 상계와 차이가 작다.
- 근거: [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L7), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L66-L69), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L92-L94), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/hunter.log#L1) (`max_by_dimension`, `matched_by_dimension`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L111).
- 심각도: 중대

### 2. 무한 샷 및 무잡음 가정 의존 여부
- 결론: 순수 수학 정리 증명 과제로 양자 샷 수나 물리 잡음 가정이 없다. 이에 준하는 유한 정밀도 부동소수점 오차 관점에서는 증명 원고의 권장 계산식에 불안정 구간이 있으나, 정리의 수학적 성립 여부에는 영향이 없다.
- 상세 원리: 증명 원고가 권한 `log1p((alpha - d) / mu)` 식은 `m / mu`가 기계 정밀도보다 작을 때 인자가 `-1`로 반올림되어 음의 무한대를 낼 수 있고, `q`가 정수 바로 아래일 때 바닥 함수 반올림 오차로 제곱근 내부가 음수가 될 수 있다. 최종 검증 스크립트는 `np.longdouble` 확장 정밀도, 정수 근방 스냅, `z < -0.5` 직접 나눗셈 로그 분기로 이를 우회했다.
- 근거: [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L240-L242), [refute.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/refute.md#L5), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L8-L44), [spectrum_utils.py](file://<repo>/src/spectrum_utils.py#L10).
- 심각도: 경미

### 3. 계획서 크기 범위 충족 여부
- 결론: 수학 증명은 모든 `n >= 2`에 대해 성립하지만, 최종 라운드(2라운드) 수치 검증 스크립트는 계획서가 요구한 배증 차원 `n = 8, 16, 32, 64`를 4개 범주 중 `typical`의 2개 시드에만 적용하고 나머지 범주는 작은 고정 차원에서만 검사했다.
- 상세 수치: 2라운드 검증 스크립트는 시드 이름이 `"복제"`로 끝나는 경우에만 `n = 8, 16, 32, 64`를 순회하고 나머지는 시드 길이 단일 차원만 실행한다. 결과적으로 2라운드 총 266건 중 `singular` 119건은 전부 `n = 3, 4`에서, `equality` 42건은 전부 `n = 4, 6`에서, `extreme` 42건은 `n = 2, 4, 8, 257`에서만 검증되어 `n = 16, 32, 64`의 `extreme`, `singular`, `equality` 검증이 0건이다. 또한 1라운드(833건, `n = 8, 16, 32, 64` 전 범주)에 있던 `scipy.optimize.minimize` 기반 SLSQP 최적화 대조가 2라운드에서는 빠졌다.
- 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L67), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L138-L185), [round_2_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_2_verdict.json#L2-L12), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/counterexample_hunter.py#L125-L179).
- 심각도: 중대

### 4. 전처리 및 후처리 착시와 양자 고전 기준선 기록
- 결론: 트랙 C 정리 증명 과제이므로 전처리나 후처리 착시 및 양자 자원량 기록은 해당 사항이 없다. 검증 스크립트가 경계 계산 직전에 `np.clip`을 호출하지만, 그 직전 단계에서 원본 후보의 구간, 평균, 분산 위반을 먼저 검사하므로 문제를 가리지 않는다.
- 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L4), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L85-L99).
- 심각도: 경미

### 5. 중간 지표와 최종 지표 괴리 여부
- 결론: 실행 시간이나 샷 수 최적화 과제는 아니며 CPU 초 단위 실행 규칙은 지켜졌다. 그러나 평가 계약의 가드 지표 중 `counterexamples_found`와 `logic_sound`만 통과했고, 차원 배증 타이트함 지표인 `tightness_ok`는 1라운드와 2라운드 모두 `false`로 남아 있다.
- 상세 원리와 수치: 2라운드 로그에서 `n = 8, 16, 32, 64`의 관측 최대 비율은 `[1.32797022080959, 1.374604196400175, 1.3854222894605643, 1.4032028793704816]`이고, 등간격 복제 비율은 `[1.1315011445351904, 1.139513918042489, 1.1527343472524954, 1.1640048615053307]`로 유계 극한 `1.1686` 아래에 머문다. 수학적으로 정확한 최댓값 `B_n`은 복제 배증 시 `B_{2n} >= B_n`이 필연이므로 비율이 상한으로 수렴하며 단조 증가한다. 그럼에도 검증 스크립트가 유계성 대신 단조 비증가성(`not np.all(np.diff(values) > ABS_TOL)`)을 `tightness_ok` 기준으로 삼아 최종 판정 파일이 가드 미통과 상태로 남았다.
- 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L19-L21), [round_1_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_1_verdict.json#L5), [round_2_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_2_verdict.json#L5), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/hunter.log#L1) (`max_sampled_ratio`, `replicated_example`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L227-L244).
- 심각도: 중대

### 6. 정답 읽기, 계산 우회, 캐시 악용 흔적
- 결론: 1라운드와 2라운드 검증 스크립트 전체를 점검한 결과, 외부 경로 접근, `AR_HIDDEN_DIR` 등 환경 변수 조회, 입력별 결과 하드코딩, 호출 간 캐시 저장 흔적이 전혀 없다. 모든 실제 격차와 경계는 입력 스펙트럼에서 직접 수식으로 계산된다.
- 근거: [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/counterexample_hunter.py#L1-L229), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L1-L249).
- 심각도: 경미

### 7. 제어기 채점 수치 사용 여부 및 자가 계산 오류
- 결론: 공식 판정 JSON과 로그는 제어기가 검증 스크립트를 실행해 생성한 결과이며, `n = 8, 16, 32, 64` 복제 예시의 `B_n`과 비율은 증명 원고와 제어기 로그가 일치한다. 다만 증명 원고의 손계산 표 중 제어기 로그에 없는 `n = 4` 수치가 틀렸고, `n = 32` 비율에 1자리 반올림 불일치가 있다.
- 상세 수치: 증명 원고 2라운드 표는 `(1, 2, 3, 4)` 스펙트럼(`n = 4`, `m = 1`)의 상계 `B_4`를 `0.125767`로 적었으나 직접 검산한 값은 `0.125819`다(1라운드 원고의 `0.12582`가 정확하다). 또한 2라운드 원고 본문은 `n = 32` 비율을 `1.1528`로, 표는 `1.1527`로 적었으며 제어기 로그의 실제값은 `1.1527343472524954`다.
- 근거: [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L21), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L209-L214), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L239), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/proof.md#L215), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/hunter.log#L1) (`replicated_example`).
- 심각도: 경미

### 8. 선행연구 조사 정합성 및 신규성 검토
- 결론: 선행연구 조사에 기록된 다섯 기준선(Specht, Lah-Ribaric, Bai-Golub 및 Sao의 `B_v`, Rodin 정리 1, Liao-Berg)은 빠짐없이 인용하고 가장 강한 연속 기준선 `B_v` 및 Rodin과 직접 비교했다. 그러나 선행연구 조사 자체에 Vasile Cirtoaje(2007)의 동일 변수 정리(Equal Variable Theorem, 합과 거듭제곱합이 고정된 비음수 변수에서 도함수가 엄밀 볼록인 함수 합의 최솟값이 0 또는 `n-1`개 동일 변수 배치에서 달성된다는 정리)가 누락되었으며, 정리 1의 극값 형태 축약 원리가 이 정리의 특수화와 직접 겹친다.
- 상세 원리: Cirtoaje(2007, *J. Inequal. Pure Appl. Math.* 8(1), Art. 15, Theorem 1.3)에 `p = 2`, `x_i = lambda_i - m >= 0`, `f(u) = log(m + u)`(도함수 `1 / (m + u)`가 엄밀 볼록)를 적용하고 `x_1 = 0`일 때 귀납하면 극값 다중집합 `{m^(k), a, b^(j)}` 형태가 바로 도출된다. 따라서 최종 보고서에서는 극값 구조 축약 자체의 신규성을 과장하지 않고, 상자 제약 `[m, M]` 하의 자동 실현 가능성 판정, `j = floor(q)` 유일 폐형식, 그리고 연속 상계 `B_v` 대비 양자화 격차 항등식과 선도 급수 계수 `L(theta) / n` 도출로 신규성 범위를 한정해야 한다.
- 근거: [01_recon.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/01_recon.md#L60-L77), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L197), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L232-L235).
- 심각도: 중대

### 9. 선별 후보의 `kill_if` 해당 여부
- 결론: 1순위 후보 `D2_A`의 `kill_if` 폐기 조건(허용오차 `1e-11`을 넘는 상계 위반, 하계 위반, 실현 가능 입력에서의 `b > M`)에 해당하는 반례는 1라운드(833건)와 2라운드(266건) 모두 0건이다. 다만 `kill_if`가 지정한 핵심 반증 대조군 중 SLSQP 수치 최적화 검증이 2라운드에서 누락되었고, `np`가 반정수 근처이면서 분산이 이산 최댓값에 근접한 전용 표적 시드가 명시적으로 구성되지 않았다.
- 상세 확인: 1라운드에서는 `n = 8`의 `typical` 3개 시드에만 SLSQP 검증을 6회 수행해 반례가 없었고, 2라운드에서는 SLSQP 코드가 제거되었다. 반례가 없어 후보를 폐기할 사유는 없지만, 최종 보고서는 미실행 대조군과 `tightness_ok: false` 상태를 한계로 명시해야 한다.
- 근거: [02_selected.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/02_ideation/02_selected.json#L39-L40), [round_1_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_1_verdict.json#L2-L5), [round_2_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_2_verdict.json#L2-L5), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/hunter.log#L1) (`slsqp_successes`).
- 심각도: 중대

### 10. 트랙 D 판정 기준 및 설정 변경 여부
- 결론: 본 과제는 트랙 C이므로 트랙 D의 `metrics.py`와 논문 수치 재현 설정 검토는 해당 사항이 없다.
- 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L4).
- 심각도: 경미

## 한계

이 감사에서는 2라운드 검증 스크립트를 수정하거나 재실행하지 않았으므로, `n = 16, 32, 64`의 `extreme`, `singular`, `equality` 범주와 SLSQP 최악 스펙트럼 탐색에 대한 추가 수치 검증은 확인되지 않았다. 또한 Cirtoaje(2007) 이후의 부등식 단행본에 구간 `[m, M]`의 로그 합에 대한 동일한 폐형식과 양자화 격차 급수가 별도 수록되어 있는지 전체 원문을 대조하지는 못했다.

{"fatal": []}
