# 연구 계획서: CSR 희소 행렬-벡터 곱(SpMV) 및 그래프 확산 커널 속도 최적화

```yaml
track: "B"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
references: []
push_remote: ""
workspace:
  focus_hint: ["src/spmv.py", "tests/test_spmv.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "기존 순수 파이썬 float64 기준 출력 대비 최대 절대 오차 max_abs_err <= 1e-12, NaN/Inf 없음, tests/test_spmv.py 통과"
  metric: "중대규모 CSR 행렬(예: n=20000, avg_degree=12, steps=10)에 대한 diffuse 실행 중앙값 시간(ms)"
  direction: "lower_is_better"
  min_improvement_pct: 2.0
budget:
  max_iterations: 4
  max_crash_repairs: 2
  max_ideation_rounds: 1
  run_limits: {codex: 3}
  bench_rounds: 3
  call_timeout_min: 10
  run_timeout_min: 3
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
      - {provider: agy, model: neon, effort: medium, role: lit_search}
  phase2_ideation:
    divergers:
      - {provider: claude, model: opus, effort: medium, lens: "NumPy 벡터화 및 메모리 접근 최적화 관점"}
      - {provider: agy, model: neon, effort: medium, lens: "SciPy 희소 행렬 및 알고리즘 구조 최적화 관점"}
    critics:
      - {provider: codex, model: sol, effort: medium}
      - {provider: claude, model: opus, effort: medium}
    selector: {provider: agy, model: neon, effort: high}
  phase3_pilot:
    builder: {provider: claude, model: opus, effort: high}
    explainer: {provider: agy, model: neon, effort: medium}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_b:
    worker: {provider: claude, model: opus, effort: medium}
    unstuck_peer: {provider: agy, model: neon, effort: high}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "수정 전 기준 코드(B0)가 작은 정확도 세트(max_abs_err <= 1e-12)와 중대규모 속도 세트(수백 ms 내외)에서 오류 없이 동작하고, 고의로 망가뜨린 출력은 test_gate.py에서 기각되는지 확인"
```

## 1. 연구 질문과 핵심 가설

`src/spmv.py`의 순수 파이썬 이중 루프로 구현된 CSR 희소 행렬-벡터 곱(`spmv`)과 감쇠 그래프 확산(`diffuse`)을, `float64` 정확도(`max_abs_err <= 1e-12`)를 유지하면서 CPU에서 크게 가속할 수 있는지 검증한다.

## 2. 기대하는 접근 방향과 허용하는 가정의 범위

- `spmv`와 `diffuse`의 공개 함수 시그니처와 반환 자료형(`np.ndarray`, `float64`)을 유지한다.
- 설치된 `numpy`, `scipy`와 표준 파이썬 최적화 기법(벡터화, `scipy.sparse.csr_matrix` 활용, 불필요한 배열 재할당 제거, in-place 갱신 등)을 허용한다.
- 입력별 결과 캐싱이나 근사(`float32` 강등, 스텝 조기 중단 등)로 정확도를 희생하는 최적화는 금지한다.
- GPU를 사용하지 않고 CPU 환경에서만 실행한다.

## 3. 이 프로젝트에서 지켜야 할 규칙

- 외부 패키지 추가 설치 없이 `TTA` 환경에 이미 설치된 `numpy`, `scipy`만 사용한다.
- `make_random_csr`의 기존 동작과 시드 재현성을 깨뜨리지 않는다.
