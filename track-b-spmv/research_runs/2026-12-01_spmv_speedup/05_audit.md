# auditor_01 (agy/neon/high)

### 감사 개요

최종 구현은 압축 희소 행(CSR: 0이 아닌 원소 값만 `data`와 열 번호 `indices`에 저장하고 각 행의 시작 위치를 `indptr`에 기록하는 형식, 예: 행별 원소 수가 2, 1, 2인 3x3 행렬의 `indptr`는 `[0, 2, 3, 5]`) 형식의 희소 행렬-벡터 곱(SpMV: 희소 행렬 `A`와 벡터 `x`의 곱 `A @ x`, 예: 20000x20000 행렬과 길이 20000 벡터의 곱)과 감쇠 확산 반복을 순수 파이썬 이중 루프에서 SciPy C++ 커널(`csr_matvec`) 기반 4스레드 병렬 구현으로 교체하였다. 이 커널은 계산 중 전역 인터프리터 잠금(GIL: 파이썬 바이트코드 동시 실행을 한 스레드로 제한하는 잠금, 예: C++ 루프가 잠금을 해제하면 4개 스레드가 행 구간을 동시에 계산)을 해제하며, 행을 비영원소 수 기준으로 4등분하고 모듈 수준 영속 스레드 풀과 스레드별 잠금 쌍으로 동기화한다.

제어기 6회 교대 확인에서 수정 전 중앙값 `462.456 ms`에서 최종 중앙값 `1.531 ms`로 `99.669%` 단축되었고 모든 정확도 조건을 통과하였다([B_confirm.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.json#L5-L8)). 치명 결함은 없으며, 기준선 비교 해석(항목 8)과 후보 기각 조건 처리(항목 9)에 중대 지적 2건이 있다.

### 항목별 감사 결과

1. 수식 내 지수 폭발, 느슨한 상한, 좁은 성립 조건
   - 결론: 이론적 상한이나 정리를 주장하는 연구는 없으며, 구현에 쓰인 대수 변형 `y = alpha * (((1 - alpha) / alpha) * x0 + A @ x)`는 표준 감쇠율 범위에서 기준과 오차 `2.78e-17` 이내로 일치한다. 다만 `alpha`로 나누는 구조 때문에 `0`에 극도로 가까운 비영 `alpha`(예: `0 < abs(alpha) < 1e-308`)나 `abs(x0) / abs(alpha)`가 `float64` 최댓값을 넘는 입력에서 오버플로와 `NaN`이 발생한다. 또한 메인 스레드에서 예외가 발생하면 작업 스레드가 잠금 대기 상태에 남아 모듈 수준 스레드 풀이 이후 큰 입력 호출에서 영구 대기하는 구조 결함이 있다.
   - 근거: [spmv.py](file://<repo>/src/spmv.py#L51-L92), [round_1_final/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_1_final/score.json#L8) (`secondary_metrics.max_abs_err = 2.7755575615628914e-17`), [B_iter_04/agent.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_04/agent.md#L10).
   - 심각도: 경미

2. 무한 샷 및 무잡음 가정 의존 여부
   - 결론: 결정론적 고전 CPU 커널 최적화 과제이므로 양자 샷 잡음 가정은 해당하지 않는다. CPU 실행 시간 잡음은 6회 확인 측정에서 최종 코드가 `1.492 ms`에서 `1.596 ms` 사이(중앙값 대비 약 `6.8%` 폭)로 변동하였다. 채택된 각 단계의 단축 폭(`B1` `99.416%`, `B2` `31.880%`, `B4` `18.456%`)은 이 변동 폭을 크게 상회하며, 잡음 범위 안이었던 `B3`(`-1.462%`)는 정상 기각되었다.
   - 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md#L70), [B_confirm.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.json#L18-L25) (`values.final`), [results.tsv](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv#L3-L6) (`delta_pct`, `spread`).
   - 심각도: 경미

3. 계획서 크기 범위보다 작은 설정에서만 나온 결과인지 여부
   - 결론: 속도 세트는 계획서가 명시한 대표 규모(`n=20000`, `avg_degree=12`, `steps=10`, `alpha=0.85`)와 정확히 일치하는 서로 다른 시드 25개 입력으로 측정되었다.
   - 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md#L20), [manifest.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/inputs/main/manifest.json#L13-L45) (`speed`, `speed_config`), [prepare.py](file://<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/prepare.py#L30-L31).
   - 심각도: 경미

4. 전처리 및 후처리 착시 여부와 자원량 기록
   - 결론: 트랙 B 고전 CPU 과제이며 입력별 행렬 검증, 비영원소 균등 행 분할(`np.searchsorted`), 출력 버퍼 할당, 스레드 동기화, 모든 확산 스텝 연산이 시간 측정 구간 안에서 실행된다. 다만 모듈 수준 `ThreadPoolExecutor`의 보조 스레드 3개 생성은 측정 직전 워밍업 호출에서 수행되어 정상 상태 호출 시간만 측정되므로, 프로세스 최초 1회 호출 시간은 이 측정값에 포함되지 않는다.
   - 근거: [run_bench.sh](file://<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/run_bench.sh#L40-L55), [spmv.py](file://<repo>/src/spmv.py#L15-L16), [spmv.py](file://<repo>/src/spmv.py#L49-L92), [B_iter_04/agent.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_04/agent.md#L4).
   - 심각도: 경미

5. 중간 지표만 개선되고 총 실행 시간이 그대로인지 여부
   - 결론: 주 지표(`diffuse` 중앙값)와 전체 벤치마크 경과 시간(`wall_time_sec`)이 함께 크게 줄었다. 6회 확인 측정에서 수정 전 `wall_time_sec`는 `18.046 s`에서 `18.493 s`(중앙값 `18.277 s`)였고, 최종 코드는 `0.261 s`에서 `0.285 s`(중앙값 `0.265 s`)로 약 69배 단축되었다. 본 실험 단계에서도 `B0` `18.311 s`, `B1` `0.294 s`, `B2` `0.287 s`, `B4` `0.262 s`로 일관되게 감소하였다.
   - 근거: [B_iter_00_baseline/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_00_baseline/score.json#L6), [results.tsv](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv#L2-L6) (`wall_time_sec`), [round_1_original/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_1_original/score.json#L6) ~ [round_6_original/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_6_original/score.json#L6), [round_1_final/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_1_final/score.json#L6) ~ [round_6_final/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_6_final/score.json#L6).
   - 심각도: 경미

6. 정답 탐색, 입력 우회, 결과 캐싱 흔적 여부
   - 결론: 실험 코드 전체에 파일 입출력, 환경 변수 접근(`AR_HIDDEN_DIR`), 입력 식별, 호출 간 결과 캐싱이 없다. 모듈 전역 상태는 임계값 상수와 스레드 풀 및 잠금 객체뿐이며, `make_random_csr`는 기준 코드와 동일하다. 벤치마크 스크립트도 서로 다른 시드 25개를 각 1회씩만 측정해 단순 결과 캐시로 속일 수 없는 구조다. 다만 입력 배열 불변 검사는 정확도 세트 9건에만 적용되고 속도 세트 25건에는 적용되지 않는다.
   - 근거: [spmv.py](file://<repo>/src/spmv.py#L1-L112), [b0_spmv.py](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/pilot/b0_spmv.py#L50-L67), [run_bench.sh](file://<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/run_bench.sh#L29-L55), [scoring_explained.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/03_pilot/scoring_explained.md#L32).
   - 심각도: 경미

7. 제어기 채점 수치와 에이전트 자체 계산 수치 구분
   - 결론: 본 실험표(`results.tsv`)의 `B0`~`B4` 수치와 최종 6회 확인(`B_confirm.json`, `B_confirm.md`)의 모든 중앙값, 개별 라운드 값, 개선 폭(`99.668936%`), 통과 여부는 제어기가 생성한 개별 `score.json` 파일들과 소수점 끝자리까지 일치한다. 반면 `Known Approach 2` 대비 단일 스레드 변형 비교(`variants_seed1000.log`, `variants_seed1001.log`), 스레드 수 탐색(`sweep_p.log`), 동시 호출 검증(`concurrency.log`), `BASE_1` 측정(`test_gate.log`)은 제어기 교대 채점이 아닌 보조 실행 결과이므로 최종 보고서에서 제어기 채점 수치와 분리해 표기해야 한다.
   - 근거: [results.tsv](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv#L2-L6), [B_iter_01/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/score.json#L4-L6), [B_iter_02/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_02/score.json#L4-L6), [B_iter_03/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_03/score.json#L4-L6), [B_iter_04/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_04/score.json#L4-L6), [B_confirm.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.json#L5-L25), [round_1_final/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_1_final/score.json#L4) ~ [round_6_final/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_6_final/score.json#L4).
   - 심각도: 경미

8. 선행연구 조사(`01_recon.md`) 대비 신규성과 기준선 비교의 타당성
   - 결론: 최종 `99.669%` 단축(`462.456 ms`에서 `1.531 ms`)의 대부분은 순수 파이썬 루프(`B0`)를 기존 표준 기준선인 SciPy C++ CSR 커널(`BASE_1`, Virtanen et al. 2020)로 대체해 얻은 결과다. `test_gate.py`의 `BASE_1` 측정값만으로도 이미 `3.338 ms`(`B0` 대비 약 `99.28%` 단축)에 도달하며, 그마저도 `01_recon.md`가 명시한 `copy=False` 대신 `copy=True`로 행렬을 매번 복사해 측정된 약한 설정이다. 단일 스레드 구현 `B1`(`2.678 ms`)은 `01_recon.md`의 Known Approaches 1과 2(`_sparsetools.csr_matvec` 직접 호출과 이중 버퍼)에 속하며, Known Approach 2 대비 2개 시드 파일럿 차이는 `seed1000` `1.68%`(`2.623 ms` 대 `2.579 ms`), `seed1001` `4.41%`(`2.617 ms` 대 `2.502 ms`)로 제어기 25입력 채점을 거치지 않았다. 따라서 기존 단일 스레드 SciPy 커널 대비 실질 추가 가속은 4스레드 행 분할 병렬화(`B2`, `B4`)가 만든 약 `1.75배`(`2.678 ms`에서 `1.531 ms`)다. 덧붙여 `01_recon.md`에는 Methodological Pitfalls, Known Results, 인용 확인 표가 없고 6편의 문헌이 `DOI/arXiv: 미확인` 상태로 남아 있다.
   - 근거: [01_recon.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/01_recon.md#L58-L106), [test_gate.py](file://<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/test_gate.py#L69-L75), [test_gate.log](file://<repo>/research_runs/2026-12-01_spmv_speedup/03_pilot/test_gate.log#L14), [variants_seed1000.log](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/pilot/variants_seed1000.log#L1-L4), [variants_seed1001.log](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/pilot/variants_seed1001.log#L1-L4), [B_iter_01/score.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/score.json#L4), [B_confirm.json](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.json#L5-L7).
   - 심각도: 중대

9. 선별 후보의 기각 조건(`kill_if`) 충족 여부
   - 결론: 두 가지 중대 사항이 확인되었다.
     첫째, 후보 `D2_A`(지수 게이지 재스케일링)는 2개 시드 파일럿에서 단순 무복사 변형 대비 `1.59%`(`seed1000`: `2.579 ms` 대 `2.538 ms`)와 `0.62%`(`seed1001`: `2.502 ms` 대 `2.487 ms`)만 빨라, 단순 변형 대비 실질 이득 없이 복잡도를 늘릴 때 기각한다는 `kill_if`에 해당하였다. 실제 `B1` 커밋(`801c0f405`)에는 `D2_A` 대신 단순 무복사 변형이 적용되었으나, `results.tsv`에는 `[D2_A] keep`으로 기록되어 있다. 최종 보고서는 `D2_A`를 기각으로 명시하고 `B1`을 단순 무복사 변형으로 분리 기재해야 한다.
     둘째, 후보 `D2_B`(4스레드 행 분할 병렬화)의 `kill_if` 1항은 `timing_rule: "single"`이 단일 스레드 전용 제약이면 기각할 것을 요구한다. 이 규칙은 저장소와 계획서에 정의가 없어 하네스 제작자와 `B2` 작업자가 입력당 1회 측정 규칙으로 해석해 멀티스레드를 허용하였다. `D2_B`의 나머지 조건(`Ap[0] > 0` 뷰 허용, GIL 해제 가속, 단일 스레드 `B1` 대비 2% 이상 가속: `B2` `31.880%`, `B4` 추가 `18.456%`)은 충족되었으나, 만약 `timing_rule: "single"`의 원래 의도가 단일 스레드 제한이라면 `B2`와 `B4`는 모두 기각 대상이며 유효 최종 결과는 단일 스레드 `B1`(`2.678 ms`)으로 축소된다.
     셋째, 후보 `D1_C`는 `B3`에서 `B2` 대비 `-1.462%` 느렸고(`1.881 ms` 대 `1.854 ms`) 비교 대상 오차가 `2.78e-17 <= 1e-15`여서 `kill_if`에 해당해 정상 기각되었다.
   - 근거: [selector.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/02_ideation/selector.md#L35-L51), [00_spec.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md#L16), [01_recon.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/01_recon.md#L10), [builder.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/03_pilot/builder.md#L23), [B_iter_01/agent.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/agent.md#L7-L13), [B_iter_02/agent.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_02/agent.md#L9), [spmv_head.py](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_02/pilot/spmv_head.py#L45-L54), [results.tsv](file://<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv#L3-L6).
   - 심각도: 중대

10. (트랙 D) 경향과 크기 수준 판정 기준 및 설정 탐색 여부
    - 결론: 이 과제는 트랙 B이므로 트랙 D 판정 항목은 해당하지 않는다. 트랙 B 채점기(`metrics.py`)는 `max_abs_err <= 1e-12`, `float64`, 유한값, 테스트 통과, 입력 불변을 엄격히 검사하며, `test_gate.py`에서 인위적 불량 결과 8종을 모두 기각하였다.
    - 근거: [00_spec.md](file://<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md#L4), [metrics.py](file://<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/metrics.py#L28-L54), [test_gate.log](file://<repo>/research_runs/2026-12-01_spmv_speedup/03_pilot/test_gate.log#L5-L15).
    - 심각도: 경미

### 한계

- `constraints.timing_rule: "single"`의 공식 정의가 저장소 안에 없어 멀티스레드(`B2`, `B4`)의 규칙 적합성은 외부 명세 확인이 필요하다.
- 제어기 속도 세트는 단일 규모(`n=20000`, `avg_degree=12`, `steps=10`, `alpha=0.85`)의 `diffuse` 정상 상태 호출만 평가하므로, 다른 규모(`nnz < 50000` 또는 `n >= 100000`), `spmv` 단독 속도, 프로세스 최초 호출 시간, `copy=False` 설정의 `BASE_1` 및 `Known Approach 2`와의 제어기 교대 비교는 확인되지 않았다.
- 극소 비영 `alpha` 입력에서의 `(1 - alpha) / alpha` 오버플로와 메인 스레드 예외 발생 시 영속 풀 교착에 대한 보호는 구현되지 않았다.

{"fatal": []}


# auditor_02 (codex/sol/high)

최종 구현은 희소 행렬을 압축 행 저장(CSR) 형식으로 읽고, 각 행에 저장된 계수만 현재 벡터와 곱한다. 예를 들어 한 행에 계수가 하나만 저장되어 있으면 그 열의 벡터 원소 하나만 곱한다. SciPy의 컴파일된 함수가 행별 곱을 계산하고, 여러 스레드가 서로 다른 행을 맡는다. 각 반복이 끝나면 계산한 벡터를 다음 반복의 입력으로 쓴다. [src/spmv.py:63](<repo>/src/spmv.py:63)

**판정.** 계획서의 대표 입력에서 `diffuse` 호출 시간 중앙값은 **462.456 ms에서 1.531 ms로 99.669% 감소**했다. 제어기 원시 기록에서 중앙값과 개선율을 다시 계산해 확인했다. 최종 확인의 정확도 검사도 모두 통과했으며, 기록된 최대 절대 오차는 `2.78e-17`이었다. 공개 함수의 전체 입력에 대한 정확도 주장에는 치명적인 반례가 있다. [B_confirm.json의 `original_median`, `final_median`, `delta_pct`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.json:5), [최종 확인 `score.json`의 `guard_pass`, `secondary_metrics.max_abs_err`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_1_final/score.json:2)

1. **수식과 성립 조건 — 치명.** 최종 코드는 초기 벡터에 `(1 - alpha) / alpha`를 먼저 곱하고, 행렬 곱을 더한 뒤 `alpha`를 곱한다. 가장 작은 양의 `float64`를 감쇠율로 두고 항등행렬과 `x0 = [1]`로 한 번 반복하면, 기준 코드는 `[1]`을 반환하지만 최종 코드는 나눗셈에서 오버플로가 발생해 `[inf]`를 반환한다. 정확도 세트에는 이 구간이 빠져 있다. 별도로 D2_A 시제품의 `alpha**(-(t+1))`는 반복 횟수에 따라 지수적으로 커지며, 제안된 주기적 재정규화는 시제품에 들어 있지 않다. 최종 코드에는 그 지수항이 없다. 별도의 오차 상한 정리는 제시되지 않았다. [src/spmv.py:49](<repo>/src/spmv.py:49), [prepare.py의 `ref_diffuse`](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/prepare.py:50), [정확도 입력 목록](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/prepare.py:19), [variants.py의 `gauge`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/pilot/variants.py:18)

2. **유한 샷과 잡음 — 경미.** 해당 없음. 이 실험은 CPU에서 주어진 배열에 대해 수치 연산을 수행한다. 양자 회로를 실행해 관측값을 얻는 샷이나 양자 장치 잡음에 대한 가정이 없다. [00_spec.md:63](<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md:63), [run_bench.sh:44](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/run_bench.sh:44)

3. **입력 규모 — 경미.** 본 실험과 최종 확인은 계획서의 대표 규모인 노드 20,000개, 평균 차수 설정 12, 확산 10회에서 수행됐다. 노드 100,000개 기록은 병렬 후보를 탐색한 파일럿에 있다. [00_spec.md:19](<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md:19), [manifest.json의 `speed_config`](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/inputs/main/manifest.json:40), [B_iter_02/pilot/pilot2.log:2](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_02/pilot/pilot2.log:2)

4. **전처리와 후처리 — 경미.** 측정 구간 안에서 배열 형식을 맞추고, 행 구간을 나누고, 각 확산 반복의 행렬 곱과 벡터 갱신을 수행한다. 측정 전 호출은 다른 입력으로 스레드 등 초기 실행 상태를 준비한다. 전처리나 후처리가 확산 계산을 대신한 흔적은 없다. 트랙 A 대조군과 양자 자원 기록은 이 CPU 실험에 해당하지 않는다. [run_bench.sh:40](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/run_bench.sh:40), [src/spmv.py:53](<repo>/src/spmv.py:53)

5. **전체 실행 시간 — 중대.** 최종 재측정에서 입력 읽기와 결과 저장을 포함한 벤치마크 구간의 중앙값도 **18.277초에서 0.265초로 98.55% 감소**했다. 단계별 효과는 더 작다. B2와 B4에서 `diffuse` 호출 시간은 각각 **31.88%**, **18.46%** 감소했고, 같은 비교의 벤치마크 구간 시간은 각각 **0.58%**, **3.82%** 감소했다. [최종 각 라운드 `bench.json`의 `bench_wall_time_sec`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm/round_1_final/result/bench.json:32), [B2 라운드 `score.json`의 `wall_time_sec`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_02/round_1_cand/score.json:6), [B4 라운드 `score.json`의 `wall_time_sec`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_04/round_1_cand/score.json:6), [results.tsv의 `delta_pct`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv:4)

6. **기준 출력 접근과 결과 재사용 — 중대.** 커널 변경 이력에서 파일이나 `AR_HIDDEN_DIR`을 읽거나, 특정 입력을 식별해 결과를 재사용하는 흔적은 없다. 호출 사이에 재사용하는 것은 작업 스레드다. `AR_HIDDEN_DIR` 참조는 채점기와 평가 준비·검증 코드에 있다. 잠긴 파일은 모두 `lock.json`의 해시와 일치했다. 측정기는 워밍업과 다른 입력을 각각 한 번 호출하므로 직전 호출의 결과를 돌려주는 방식은 검출할 수 있다. 공개된 고정 입력 전체에 대한 사전 계산을 배제하는 별도 검사는 없다. [src/spmv.py:12](<repo>/src/spmv.py:12), [run_bench.sh:40](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/run_bench.sh:40), [metrics.py:11](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/metrics.py:11), [lock.json](<repo>/research_runs/2026-12-01_spmv_speedup/lock.json)

7. **채점 출처 — 경미.** `bench.json`의 입력별 시간으로 다시 계산한 중앙값이 각 라운드 `score.json`의 `primary_metric`과 일치했다. 본 실험의 집계는 `results.tsv`와, 최종 확인의 집계는 `B_confirm.json` 및 `B_confirm.md`와 일치했다. 최종 확인은 같은 평가 입력을 사용한 트랙 B 재측정이다. 트랙 A의 독립 최종 시험과 평균·표준오차 판정은 해당하지 않는다. [results.tsv](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv), [B_confirm.json의 `values`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.json:9), [B_confirm.md](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_confirm.md), [prepare.py:2](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/prepare.py:2)

8. **신규성과 선행 기준선 — 중대.** SciPy 커널 직접 호출과 출력 배열 재사용은 조사에 이미 알려진 접근으로 적혀 있다. 최종 확인의 비교 대상은 순수 파이썬 기준 코드다. 파일럿의 SciPy 기준선은 `copy=True`로 행렬을 만들고 반복마다 상수항을 다시 계산한다. 조사에서 제시한 `copy=False`와 상수항 사전 계산을 적용한 기준선보다 불리한 구성이다. 조사에 열거된 병렬 기준선과의 직접 비교 및 인용 확인 표도 없다. 제어기 결과는 저장소 최적화의 성능 근거로 사용할 수 있다. [01_recon.md의 `SoTA Baselines`](<repo>/research_runs/2026-12-01_spmv_speedup/01_recon.md:56), [알려진 접근](<repo>/research_runs/2026-12-01_spmv_speedup/01_recon.md:78), [test_gate.py의 `base1_diffuse`](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/test_gate.py:69)

9. **후보별 기각 조건 — 중대.**
   - **D2_A.** 지수 재스케일링 시제품은 행렬 계수에 감쇠율을 미리 곱하는 대조군보다 **3.24%와 5.00%** 빨랐다. 단순 변형 대비 이득은 **1.59%와 0.62%**였고, 재정규화가 포함된 구현의 이득은 확인되지 않았다. B1의 채택 기록은 단순 변형에 해당한다. 지수 재스케일링 자체는 채택되지 않았다. [기각 조건](<repo>/research_runs/2026-12-01_spmv_speedup/02_ideation/02_selected.json:34), [파일럿 로그 첫 입력](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/pilot/variants_seed1000.log:1), [둘째 입력](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_01/pilot/variants_seed1001.log:1)
   - **D2_B.** 동일 코드에서 스레드 수를 바꾼 파일럿의 중앙값은 단일 스레드 **2.543 ms**, 네 스레드 **1.618 ms**였다. 성능 기각 조건에는 해당하지 않는다. 계획서는 `timing_rule: "single"`의 의미를 정의하지 않고, 채점 코드도 스레드 수를 검사하지 않는다. 이 규칙이 단일 스레드 실행을 뜻하면 병렬 최종본은 기각 대상이다. [스레드 비교 로그](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_04/pilot/sweep_p.log:1), [기각 조건](<repo>/research_runs/2026-12-01_spmv_speedup/02_ideation/02_selected.json:42), [00_spec.md:16](<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md:16)
   - **D1_C.** 기준 코드와 같은 연산 순서를 적용한 병렬 변형은 정확도 검사를 통과했지만, 제어기 비교에서 직전 채택 코드보다 **1.46% 느려** 폐기됐다. 작은 양의 감쇠율에서 나눗셈을 피하는 수치적 이점은 이 속도 판정과 별개다. [B_iter_03/score.json의 `guard_pass`, `delta_pct`](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_03/score.json:3), [results.tsv:5](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/results.tsv:5)

10. **트랙 D 판정과 논문 설정 탐색 — 경미.** 해당 없음. 평가 코드는 기준 출력과의 오차를 검사하고 입력별 실행 시간의 중앙값을 계산한다. 논문 수치에 맞춰 경향이나 크기를 판정하는 단계는 없다. 기록된 스레드 수 탐색은 실행 시간 최적화를 위한 파일럿이다. [metrics.py:24](<repo>/research_runs/2026-12-01_spmv_speedup/evaluation/metrics.py:24), [sweep_p.py:9](<repo>/research_runs/2026-12-01_spmv_speedup/04_main/B_iter_04/pilot/sweep_p.py:9)

**한계.** 최초 호출의 초기화 시간, 동시 호출 처리량, 다른 행렬 분포에서의 최종 성능, `spmv` 단독 가속은 제어기 기록에서 확인되지 않았다. 저장 파일과 수식으로 감사했으며 코드 실행이나 실험 재측정 없이 파일 변경도 없었다.

{"fatal":["src/spmv.py:49–68의 `(1 - alpha) / alpha`는 유효한 극소 양의 감쇠율에서 오버플로한다. 항등행렬과 x0=[1]에서 기준식(evaluation/prepare.py:50–61)은 유한값을 유지하므로 최종 구현의 전체 입력 정확도 보장이 성립하지 않는다."]}