# auditor_01 (agy/neon/high)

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


# auditor_02 (codex/sol/high)

트랙 C 연구 산출물의 원본 증명, 반례 탐색 코드, 실행 로그, 선행연구 조사 문서를 직접 대조한 감사 결과다.

이 연구의 주 정리는 평균 `mu`와 분산 `v`가 주어진 구간 `[m, M]` 안의 `n`개 양의 고유값에 대해, 로그행렬식 Jensen gap(산술평균의 로그에서 고유값 로그의 평균을 뺀 값, 예: `(1, 4)`에서 `log(2.5) - (log(1) + log(4))/2`)의 정확한 유한 차원 최댓값 `B_n`과 최솟값 `B_n_low`, 그리고 연속 분포 최적 상계 `B_v`와의 양자화 격차를 닫힌 형태로 구한다. 증명 본문의 핵심 대수 논증(보조정리 1, 보조정리 2, 정리 1, 정리 2, 명제 3에서 명제 5)은 모두 성립하며 수치 반례도 0건이다. 다만 요약 문구의 계수 누락, 최종 라운드 수치 검증의 차원 및 최적화 대조 축소, 제어기 판정 지표 `tightness_ok: false`와 계획서 가드의 불일치, 그리고 선행연구 조사에서 누락된 Equal Variable 정리에 따른 신규성 범위 조정 등 중대 지적 4건이 확인되었다.

### 1. 지수 폭발 항, 공허한 상한(vacuous bound), 과도하게 좁은 조건 여부
- **결론:** 지수 폭발 항은 없고 정리 1의 가정(`n >= 2`, `0 < m < M`, `v > 0`, 실현 가능 집합 비공집합)은 계획서의 양의 정부호 행렬 전체를 덮어 과도하게 좁지 않다. 그러나 세 지점에서 상한의 크기와 범위에 중대한 제한이 드러난다. 첫째, 요약 문구가 연속 상계와의 차이를 `1/n` 이하로 단정했으나 실제 정리 2(ii)의 상한은 매개변수 의존 계수 `(1 - theta) * phi(u)`가 곱해진 `(1 - theta) * phi(u) / n`이다. `b_inf / m`이 크거나 `m`이 0으로 갈 때 `phi(u)`는 로그 속도로 발산하므로 `1/n` 이하라는 요약은 거짓이다. 둘째, 고정된 스펙트럼에 느슨한 하한 `m`을 0으로 보내면 `mu^2 <= (n - 1) * v`인 영역에서 `B_n`과 실제값 대비 비율 `B_n / G`가 `(k_0 / n) * log(1 / m)` 속도로 발산한다(실제 라운드 1 로그에서 `(1, 1, 4)`에 `m = 1e-90`을 주면 비율이 `298.80`까지 커진다). 명제 3은 같은 입력만 쓰는 모든 유효 상계에서 이 발산이 불가피함을 보이지만, 특이 극한에서는 상한이 크게 느슨해진다. 셋째, 정리 2(iii)의 나머지항 상계 `(3/2) * (c / m)^2 / (n * j)`는 `1 / m^2`에 비례해 커지므로 `m`이 작고 `n`이 충분히 크지 않으면 오차 상한이 공허해진다.
- **근거:** [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L7) (요약의 `1/n 이하` 진술), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L66-L70) (정리 2(ii)와 2(iii)), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L92-L94) (명제 5의 발산 조건), [refute.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/refute.md#L4), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/hunter.log#L1) (`rodin_threshold` 및 `max_by_dimension` 키).
- **심각도:** 중대

### 2. 무한 샷 및 무잡음 가정 의존 여부
- **결론:** 이 연구는 양자 회로 측정이나 통계적 샷 모델이 아닌 결정론적 스펙트럼 부등식(트랙 C)이므로 샷 수 가정 자체가 해당하지 않는다. 유사한 수치 안정성 관점에서 살펴보면, 증명 본문 6절의 권장 계산식 `log1p((alpha - d) / mu)`와 정수 `q` 근방 `floor(q)` 처리 설명은 유한 정밀도 부동소수에서 반올림으로 인자가 `-1`이 되거나 제곱근 내부가 음수가 될 수 있어, 실제 검증 스크립트는 `z < -0.5`에서 직접 비 로그를 쓰고 정수 근방 `q`를 반올림 보정한다. 이 구현 주의는 정리의 수학적 성립을 해치지 않는다.
- **근거:** [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L240-L242), [refute.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/refute.md#L5), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L22-L26) 및 [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L41-L45).
- **심각도:** 경미

### 3. 계획서 크기 범위보다 작은 설정에서만 나온 결과인지 여부
- **결론:** 해석적 증명은 모든 `n >= 2`에서 성립한다. 그러나 최종 라운드(라운드 2)의 수치 반례 탐색기는 계획서가 지정한 배증 차원 `n = 8, 16, 32, 64`를 `typical` 범주의 복제 표본 2종에만 적용했다. `singular` 범주 119건 전체는 `n = 3` 또는 `n = 4`에서만, `equality` 범주 42건 전체는 `n = 4` 또는 `n = 6`에서만 점검되었고, `extreme` 범주도 `n = 2, 4, 8, 257`만 검사해 `16, 32, 64`를 거치지 않았다. 라운드 1 탐색기는 4대 범주 전체를 `n = 8, 16, 32, 64`에서 총 833건 검사하고 `SLSQP` 수치 최적화 대조도 6회 수행했으나, 라운드 2 탐색기는 총 266건으로 축소하면서 `scipy.optimize` 기반 `SLSQP` 대조도 제거했다. 선별 계획이 요구한 범주별 수천 건 규모에도 미치지 못한다.
- **근거:** [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L67), [02_selected.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/02_ideation/02_selected.json#L39-L40) (`D2_A.pilot_setup`, `D2_A.kill_if`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L126-L185), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/hunter.log#L2) (`tested_cases: 266`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/counterexample_hunter.py#L125-L179).
- **심각도:** 중대

### 4. 전처리 및 후처리 착시와 양자 기준선, 자원량 기록 여부
- **결론:** 트랙 C 이론 증명 과제로서 트랙 A의 전처리/후처리 대조군이나 양자 자원량 기록(`resources.json`) 대상이 아니다. 검증 코드 내부에서 경계 스펙트럼의 로그를 계산할 때 구간 `[0, 1]`로 클리핑(`np.clip`)하는 단계가 있으나, 클리핑 직전에 원시 후보의 구간 이탈 여부를 `128 * EPS` 기준으로 별도 검사하므로 위반을 가리는 착시는 없다.
- **근거:** [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L85-L99).
- **심각도:** 경미

### 5. 중간 지표만 개선되고 총 실행 시간이나 샷 수가 그대로인지 여부
- **결론:** 실행 시간(second pass)이나 샷 수 지표가 없는 트랙 C 과제이므로 해당 사항이 없다. 수치 검증 스크립트도 `numpy` 연산만으로 CPU에서 즉시 종료되는 구조다.
- **근거:** [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L19-L22), [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L71).
- **심각도:** 경미

### 6. 정답 열람, 외부 경로 접근, 입력 인식 건너뛰기, 캐시 속임 흔적 여부
- **결론:** 부정 계산이나 평가 정답 접근 흔적이 없다. 라운드 1과 라운드 2의 반례 탐색기 모두 표준 라이브러리 `json`과 `numpy`(라운드 1은 `scipy.optimize` 포함)만 불러오며 파일 입출력, 환경 변수 조회(`AR_HIDDEN_DIR`), 외부 경로 읽기, 호출 간 캐시 저장 코드가 전혀 없다. 모든 검증 수치는 코드 내부에서 생성한 스펙트럼에 수학 공식을 직접 대입해 계산했다.
- **근거:** [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/counterexample_hunter.py#L3-L6), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L3-L5), [spectrum_utils.py](file://<repo>/src/spectrum_utils.py#L1-L23).
- **심각도:** 경미

### 7. 제어기 채점 수치 사용 여부 및 최종 판정 일치 여부
- **결론:** 두 가지 중대한 불일치가 확인된다. 첫째, 제어기가 기록한 최종 판정 `round_2_verdict.json`에서 `counterexamples_found`는 `0`, `logic_sound`는 `true`이지만 `tightness_ok`는 `false`다. 이는 반례 탐색기가 배증 시 비율 수열이 단조 증가하면 무조건 실패(`not np.all(np.diff(values) > ABS_TOL)`)로 판정하도록 작성되었기 때문이다. 실제로 `(1, 2, 3, 4)` 복제 표본의 `B_n / G`는 `n = 8, 16, 32, 64`에서 `1.131501`, `1.139514`, `1.152734`, `1.164005`로 증가하지만 이는 연속 최적 극한 `B_v / G = 1.168594` 아래에서 유계 수렴하는 현상(명제 4)이다. 그럼에도 제어기 기계 판정상 가드 항목 `tightness_ok`가 실패로 남았으므로 최종 보고서는 이 불일치를 숨기지 않고 명시해야 한다. 둘째, 증명 본문 4절의 수치는 실행 권한 제한 때문에 제어기 로그가 아니라 증명자의 손계산에 의존한다. 복제 표본 표는 제어기 로그 `C_round_02/hunter.log`와 소수 4자리까지 일치하나 본문 21행에 `n = 32` 비율이 `1.1528`로 적혀 212행 및 로그 값 `1.1527`과 끝자리가 다르고, `[1, 10]` 균등 표본 예측(`1.68`, `4.02`)과 `n(B_v - B_n)` 대 `L(theta)` 수치 비교는 제어기 로그에 기록되지 않았다. 트랙 A의 3배 표준오차 검사는 해당 없다.
- **근거:** [round_2_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_2_verdict.json#L1-L18) (`tightness_ok: false`), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/hunter.log#L1-L2) (`replicated_example`, `max_sampled_ratio`, `max_fixed_moments_ratio`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L223-L231), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L21), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L201-L221), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L239).
- **심각도:** 중대

### 8. 선행연구 조사와의 정합성 및 신규성, 기준선 비교 적정성
- **결론:** 선행연구 문서 `01_recon.md`에 수록된 기존 결과(`Specht`, `B_mu`, `B_v`, `Rodin`, `Liao-Berg`)를 새 결과처럼 포장한 부분은 없으며, 최강 연속 2차 모멘트 기준선 `B_v` 및 유한 차원 양수 기준선 `Rodin`과 직접 비교했다. 인용 확인 표의 15건 중 13건이 조회 확인되었고 429 제한으로 실패한 2건 중 `Liao-Berg`는 동일 arXiv 항목이 확인되었다. 그러나 감사 과정에서 웹 문헌을 독립 확인한 결과, `01_recon.md`가 누락한 선행연구인 Vasile Cirtoaje (2007, "The Equal Variable Method", JIPAM Vol. 8, Issue 1, Art. 15)의 정리 1.3(EV-Theorem)이 이미 음이 아닌 변수 `x_i >= 0`에서 합과 제곱합이 고정되고 `f'(x)`가 엄격 볼록할 때 `sum f(x_i)`의 최솟값이 `x_1 = 0` 또는 `0 < x_1 <= x_2 = ... = x_n`에서 발생함을 증명했다. `x_i = lambda_i - m >= 0`과 `f(x) = log(m + x)`(`f'(x) = 1 / (m + x)`는 엄격 볼록)에 이 정리를 재귀 적용하면 정리 1의 극값 형태 `{m^(k), a, b^(j)}` 축약 자체가 이미 따라 나온다. 따라서 본 연구의 실질적 신규성은 극값 구조 축약 원리가 아니라, `j = floor(q)`의 유일 폐형식 및 상한 `b <= M` 자동 충족, 양측 정확 경계, `B_v - B_n`의 닫힌 항등식과 `O(1 / n)` 선도 급수 계수 `L(theta)`, 배증 단조 수렴성, 특이 극한 임계 조건 `mu^2 > (n - 1) * v`로 한정해 서술해야 한다.
- **근거:** [01_recon.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/01_recon.md#L58-L77) (`Known Results`), [01_recon.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/01_recon.md#L106-L124) (`Citation Verification`), [proof.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/proof.md#L230-L235) (equal variable method 선행 출판 미확인 메모), 독립 문헌 확인: Vasile Cirtoaje (2007), *The Equal Variable Method*, JIPAM 8(1), Art. 15, Lemma 1.1 및 Theorem 1.3.
- **심각도:** 중대

### 9. 선별 후보의 `kill_if` 해당 여부
- **결론:** 실행된 1순위 후보 `D2_A`의 `kill_if` 폐기 조건(허용오차 `1e-11`을 넘는 `G > B_n`, `G < B_n_low`, 또는 실현 가능 스펙트럼에서 `b > M` 반례 1건 이상)에 해당하는 결과는 라운드 1(833건)과 라운드 2(266건) 모두 0건으로 기각 사유가 발생하지 않았다. 핵심 반증 대조군 가운데 반정수 근방 `q`와 최대 분산 경계(`b = M`) 조합 및 하계 `m` 경계 극단 스펙트럼은 라운드 2의 `여러 겹의 끝점`(n=257)과 `상하계 동시 등호`(n=6) 등에서 점검되었다. 다만 세 번째 핵심 대조군인 `SLSQP` 수치 최적화 대조는 라운드 1의 `n = 8` 3개 시드(상하계 총 6회 성공)에만 있고 라운드 2 탐색기에서는 생략되었다.
- **근거:** [02_selected.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/02_ideation/02_selected.json#L40) (`D2_A.kill_if`), [round_1_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_1_verdict.json#L2-L4), [round_2_verdict.json](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/round_2_verdict.json#L2-L4), [hunter.log](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_01/hunter.log#L1) (`slsqp_successes: 6`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L145) 및 [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L160).
- **심각도:** 경미

### 10. 트랙 D 판정 기준(`metrics.py`) 느슨함 및 설정 탐색 흔적 여부
- **결론:** 트랙 C 과제이므로 트랙 D의 `metrics.py`와 논문 설정 재현 점검은 해당하지 않는다. 참고로 본 연구의 반례 허용오차 `1e-11`(`np.longdouble`)은 느슨하지 않고 엄격한 편이며, 반대로 `tightness_ok` 판정식은 7번 항목에서 지적한 것처럼 유계 수렴하는 단조 증가 비율을 실패 처리하는 과도한 엄격성 문제를 가진다.
- **근거:** [00_spec.md](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/00_spec.md#L4) (`track: "C"`), [counterexample_hunter.py](file://<repo>/research_runs/2026-12-01_logdet_gap_bound/04_main/C_round_02/counterexample_hunter.py#L8-L10).
- **심각도:** 경미

{"fatal": []}
