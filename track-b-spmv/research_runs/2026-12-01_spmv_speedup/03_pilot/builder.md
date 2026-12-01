평가 하네스를 만들었고, 네 스크립트 모두 오류 없이 돌았습니다. 기준 코드(B0, 수정 전 순수 파이썬 구현)는 정확도 검사(guard)를 통과했고, test_gate.py는 일부러 망가뜨린 결과 8종을 모두 기각했습니다. 다만 측정 잡음이 계획서의 최소 개선 기준인 2%보다 클 수 있다는 문제가 남아 있습니다(아래 첫 항목).

**실행 결과**
- `prepare.py`: 정확도 세트 9개와 속도 세트 25개를 만들었습니다(13초). inputs 폴더는 104 MB이고, 숨김 기준은 4.1 MB입니다.
- `test_gate.py`: exit 0입니다.
  - (a) B0 기준 출력 자체는 통과합니다.
  - (b) 불량 결과 8종은 모두 guard 실패로 처리됩니다: 1e-9 섭동, NaN, float32 출력, 케이스 누락, 시간 누락, 테스트 실패, 입력 배열 변형, ndarray가 아닌 반환.
  - (c) SciPy 기준선(BASE_1, `csr_matrix @ x`)을 재현했고 통과합니다. max_abs_err는 0.0입니다.
- B0 벤치(`bash run_bench.sh ../03_pilot/B0_bench` 뒤 `metrics.py`): 전체 18초가 걸렸습니다. 아래 수치는 metrics.py가 출력한 JSON의 키입니다.

| 키 | 값 |
|---|---|
| guard_pass | true |
| primary_metric (ms) | 455.93 |
| max_abs_err | 0.0 |
| min_ms / max_ms | 449.07 / 515.78 |
| n_speed_inputs | 25 |

**지시와 다르게 하거나 판단한 점**
1. **측정 시간과 잡음.** 지시문은 "한 번 측정에 10초 이상"을 요구했지만, 계획서는 n=20000 크기와 실행 제한 3분을 정해 두었습니다. B0가 3분 안에 끝나야 해서 계획서 크기를 따랐습니다. 대신 서로 다른 시드의 입력 25개를 각각 한 번씩 재고 그 중앙값을 metric으로 씁니다.
   - 최적화된 코드는 한 번에 3 ms 수준이라, test_gate의 SciPy 기준선을 반복 실행하면 중앙값이 3.21–3.35 ms(약 4%) 사이에서 흔들렸습니다. 이 범위는 2% 기준보다 넓습니다. 3.21, 3.31, 3.35, 3.21 ms는 반복 실행 때 test_gate의 (c) 줄 출력에서 옮겨 적었고, 파일로는 저장하지 않았습니다.
   - 줄이려면 속도 세트 입력 수를 늘리거나 n을 키워야 합니다. 어느 쪽으로 할지 정해 주세요.
2. **timing_rule "single".** 이 값의 정의가 저장소에 없어서 "입력마다 한 번만 측정한다"는 뜻으로 해석했습니다. 스레드 수는 제한하지 않았습니다. 그래서 멀티스레드 후보(D2_B)도 그대로 측정됩니다.
3. **guard 추가 항목.** 계획서의 guard 외에 세 가지를 더 검사합니다: spmv 출력도 B0와 비교, 호출자 입력 배열이 바뀌지 않았는지, 빈 행·중복 열·int32 인덱스를 가진 수작업 행렬. guard가 실패하면 primary_metric은 null로 나옵니다.
4. **최종 시험 세트.** 트랙 B라서 `$AR_HIDDEN_DIR/final/`은 만들지 않았습니다.
5. **inputs 용량.** inputs 104 MB는 `git status`에 나타나지 않았습니다. evaluation 폴더 전체가 무시 대상으로 보이는데, 어느 규칙 때문인지는 확인하지 않았습니다.

**만든 파일** (모두 `research_runs/2026-12-01_spmv_speedup/` 아래)
- `evaluation/prepare.py`: 저장소의 `make_random_csr`로 입력을 만들어 `inputs/main/`에 저장합니다. 그 안에 옮겨 둔 B0 사본으로 기준 출력을 계산해 `$AR_HIDDEN_DIR/main/`에 씁니다.
- `evaluation/metrics.py`: 결과를 B0 기준과 비교해 guard(오차 1e-12 이하, float64, 유한값, 테스트 통과, 입력 불변)를 판정하고, 속도 세트 시간의 중앙값을 JSON 한 줄로 출력합니다.
- `evaluation/test_gate.py`: 위의 (a) 정답 통과, (b) 불량 결과 기각, (c) SciPy 기준선 재현을 검사합니다.
- `evaluation/run_bench.sh`: 저장소 테스트, 정확도 세트, 다른 입력으로 한 워밍업, 속도 세트의 입력별 1회 측정, 메모리 측정을 차례로 돌려 result_dir에 씁니다.
- `03_pilot/B0_bench/`: B0로 한 벤치 결과입니다(bench.json, 출력 npz, tests.log).
