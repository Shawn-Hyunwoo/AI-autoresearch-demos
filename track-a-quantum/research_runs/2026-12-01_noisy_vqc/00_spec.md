# 연구 계획서: 유한 샷과 노이즈 환경의 4~6큐빗 변분 양자 분류기 vs 고전 커널 및 푸리에 기준선

```yaml
track: "A"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
references: []
push_remote: ""
workspace:
  focus_hint: ["src/vqc_baseline.py", "tests/test_vqc_baseline.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "모든 예측 확률/라벨이 유한하고 평가 대상 id가 정답과 일치하며, 양자 후보는 resources.json(큐빗 수, 깊이, 2큐빗 게이트 수, 샷 수)을 기록함"
  metric: "분류 정확도 accuracy (높을수록 우수)"
  direction: "higher_is_better"
budget:
  max_iterations: 4
  max_crash_repairs: 2
  max_ideation_rounds: 1
  run_limits: {codex: 4}
  seeds: 3
  seed_parallel: auto
  call_timeout_min: 10
  run_timeout_min: 3
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
      - {provider: agy, model: neon, effort: high, role: lit_search}
  phase2_ideation:
    divergers:
      - {provider: claude, model: opus, effort: medium, lens: "데이터 재업로딩 및 투영 양자 커널 관점"}
      - {provider: agy, model: neon, effort: medium, lens: "고전 푸리에 대리 모델 및 반증 대조 관점"}
    critics:
      - {provider: codex, model: sol, effort: medium}
      - {provider: claude, model: opus, effort: medium}
    selector: {provider: agy, model: neon, effort: high}
  phase3_pilot:
    builder: {provider: claude, model: opus, effort: high}
    explainer: {provider: agy, model: neon, effort: medium}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_a:
    experimenter: {provider: claude, model: opus, effort: medium}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "단순 1층 VQC와 고전 RBF 커널 기준선이 4큐빗 주기적 패리티 과제에서 정상 채점되고 resources.json이 생성되며, 불량 출력은 test_gate.py에서 기각되는지 확인"
```

## 1. 연구 질문과 핵심 가설

`src/vqc_baseline.py`의 단순 1층 변분 양자 분류기에서 출발해, 4큐빗 및 6큐빗 주기적 위상 상관 분류 과제에서 개선된 양자 분류기(예: 데이터 재업로딩 VQC, 투영 양자 커널 등)가 동일한 데이터 분할 아래 고전 기준선(조정된 RBF 커널, 고전 랜덤 푸리에 특성 대리 모델) 대비 실제로 유리한 구간이 있는지, 그리고 유한 샷(예: `shots=256, 1024`)과 현실적 탈분극 노이즈(`p=0.005~0.01`, `_noisy`)에서 성능이 어떻게 변하는지 검증한다.

## 2. 기대하는 접근 방향과 허용하는 가정의 범위

- 양자 후보마다 `resources.json`(큐빗 수, 회로 깊이, 2큐빗 게이트 수, 샷 수)과 `_noisy` 노이즈 경우를 반드시 함께 기록한다.
- 고전 기준선(RBF 커널, 푸리에 대리 모델)도 양자 후보와 비슷한 수준으로 하이퍼파라미터를 조정해 공정하게 비교한다. 양자 모델이 고전 대리 모델에 지거나 노이즈에서 우위가 사라지면 그 한계를 그대로 결론으로 보고한다.
- 4~6큐빗 규모에서 CPU만으로 수 초~수십 초 내에 끝나도록 표본 수(예: `N_train <= 200`, `N_val <= 100`)와 학습 스텝을 가볍게 유지한다.

## 3. 이 프로젝트에서 지켜야 할 규칙

- 추가 패키지 설치 없이 `TTA` 환경에 설치된 `numpy`, `scipy`, `qiskit`, `pennylane`만 사용한다.
- 비현실적인 과도한 노이즈가 아니라 현실적 장치 수준(`p <= 0.02`)과 유한 샷 조건을 우선 검증한다.
