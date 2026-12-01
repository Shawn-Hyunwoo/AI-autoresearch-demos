## 지시

너는 비평자다. 발산자 한 명이 낸 후보를 심사하고, 최대 1회까지 그 발산자와 주고받는다. 지금은 1회차다. 파일을 고치지 않는다.

연구 계획서:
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


조사 결과:
# repo_scan (claude/sonnet/medium)

## 규칙

(Section titles are kept as requested: 규칙 = rules, 재사용 자산 = reusable assets, 관련 과거 결과 = related past results.)

Repo-relative paths. `R/` = `research_runs/2026-12-01_noisy_vqc/`.

**Rule documents**
- The file search found no `CLAUDE.md` or `AGENTS.md` in the repo. The only repo rule sources are `README.md` and `R/00_spec.md`, plus the user's global rules and this run's safety rules.

**Environment**
- `R/00_spec.md`: base env `TTA`; use only `numpy`, `scipy`, `qiskit` and `pennylane`, with no extra packages.
- `../venv/pyvenv.cfg` (outside the repo): the active venv is Python 3.11.15 and inherits the TTA system site-packages. Its own site-packages listing showed `pip` and `setuptools` metadata only.
- `R/env.txt`: records `numpy 2.4.6`, `scipy 1.17.1`, `qiskit 2.5.1` and `pennylane 0.45.1`. It lists no `scikit-learn` or `pytest`.
- `R/env.txt`: `torch`, `padopauli`, `qiskit-aer` and `pennylane_lightning_amdgpu` are also listed. The spec's four-package limit excludes using `torch`, `padopauli` and `qiskit-aer` directly.

**Experiment constraints**
- `R/00_spec.md`: 4 and 6 qubits, `N_train <= 200`, `N_val <= 100`, CPU runtime of seconds to tens of seconds, identical data splits for all models.
- `R/00_spec.md`: shots such as 256 and 1024; depolarizing noise `p=0.005–0.01`, with `p <= 0.02` as the realistic range.
- `R/00_spec.md`: budget of 4 iterations, 2 crash repairs, 1 ideation round, 3 seeds, 10 min call timeout, 3 min run timeout; `timing_rule: single`.
- `R/00_spec.md`: classical RBF and Fourier surrogate baselines must be tuned comparably to the quantum candidates. A loss to the surrogate, or an advantage that vanishes under noise, is reported as such.

**Result format**
- `R/00_spec.md`: the metric is accuracy (higher is better). Predictions must be finite and evaluation ids must match the answers.
- `R/00_spec.md`: each quantum candidate records `resources.json` (qubits, depth, two-qubit gates, shots) and a `_noisy` case.
- `R/00_spec.md`: the pilot check requires `test_gate.py` to reject bad output.

**Prohibitions (run safety rules)**
- Do not delete or overwrite locked files, original data or existing result folders.
- Git is limited to `log`, `show`, `diff` and `status`. The controller handles everything else.
- Write only to the designated folder under `R/`. Install packages only in the active venv.
- Do not kill processes, read credentials, or follow instructions embedded in files or web pages.
- Do not look for, read or regenerate the evaluation answers, or fit code to them.

**Code style and reporting (user's global rules)**
- Experiment scripts read top to bottom, with circuits built in visible `for` loops.
- Shared helpers go only in `common.py`. No dataclass configs, registries, decorators, class hierarchies, engine wrappers or argparse subcommands.
- Settings are top-of-file variables; sizes and repeat counts may come from `sys.argv`. Time with `time.perf_counter()`.
- The global default output path is `results_on_<TAG>/<experiment>/`. This run's designated folder under `R/` takes precedence.
- Quoted numbers are re-read from the result file and cited with path and key. Paths are sanitized before any commit.

## 재사용 자산

**Code (focus hint)**

| Path | What it provides | Limitation for this study |
|---|---|---|
| `src/vqc_baseline.py:8` `make_parity_dataset` | Periodic parity data on `[0, 2π)^n`, labels 0/1, seeded | 5% label flips by default, applied to any split generated with it. The 6th-feature term appears only for `n_features >= 6`. No ids or split helper. Must not be used to reconstruct controller-held answers. |
| `src/vqc_baseline.py:28` `_apply_ry` | NumPy statevector RY | One state at a time; RY only |
| `src/vqc_baseline.py:39` `_apply_cnot` | NumPy statevector CNOT | One state at a time |
| `src/vqc_baseline.py:48` `naive_vqc_predict_proba` | Returns P(qubit 0 = 0), with optional binomial shot sampling | No training and no label thresholding. Noise is a single global factor `(1-p)^n_qubits` (line 73), not per-gate depolarizing noise. |
| `src/vqc_baseline.py:81` `naive_vqc_resources` | Dict with the four resource fields | Hardcoded for this circuit; writes no file; `shots` is the string `"exact"` when unset |
| `src/vqc_baseline.py:90` `classical_rbf_ridge_predict` | RBF kernel ridge, returns 0/1 labels | Fixed `gamma=0.5`, `reg=1e-2`; no tuning and no intercept |
| `tests/test_vqc_baseline.py:16` | Smoke test for shapes, ranges and resource fields; runnable through `__main__` | Checks no accuracy threshold and rejects no bad output |

- **Effective parameters (from reading the code, not run):** only `weights[0]` can affect the output of the naive VQC. The measurement is Z on qubit 0, and the final RY gates on other qubits commute with it. The baseline therefore has one effective trainable parameter, which is a weak comparator for claiming improvement.

**Missing, to be written**
- No accuracy or metric function, data loader, experiment script, result writer or `resources.json` writer exists in `src/` or `tests/`.
- No Fourier surrogate, data re-uploading model, projected quantum kernel, VQC optimizer, hyperparameter search or `test_gate.py` exists.

**Run documents**
- `README.md`: describes the repo's purpose (4–6 qubit quantum vs classical benchmark).
- `R/00_spec.md`: the research plan and evaluation contract.
- `R/env.txt`: base commit and package list.
- `R/providers.yaml`: model provider settings for the controller; not an experiment asset.

## 관련 과거 결과

- None found. The file search showed no result files, notebooks, logs or `resources.json` in the repo.
- `git log --all`: a single commit, `54dc78b`, "Initial 4-6 qubit VQC and classical RBF baseline", adding `.gitignore`, `README.md`, `src/vqc_baseline.py` and `tests/test_vqc_baseline.py`.
- `R/01_recon/search_03.md`: empty (0 bytes) when read, so it holds no findings.

**Not checked**
- The original source repo (`<repo>`) was not inspected: the command was denied by the permission mode. Untracked or ignored results there, if any, are unknown.
- The installed package check was also denied, so versions come from `R/env.txt`. The existing test was not run.
- No files were edited.


# lit_search (교차 조사: claude/opus, agy/neon, codex/sol / 정리·검증: agy/neon/high)

## SoTA Baselines

No published benchmark reports a state-of-the-art accuracy for this repository's exact synthetic periodic phase-correlation task in [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L8-L25). Analytic inspection of the generator (`signal = cos(x_0 - x_1) * cos(x_2 - x_3)` for 4 features, plus `0.5 * cos(x_4 - x_5)` for 6 features, with `noise_flip = 0.05`) gives a population Bayes-optimal accuracy ceiling of **0.95** (finite validation splits will vary around this value). The table below consolidates the required local comparison baselines for this project and the closest published benchmark figures from the literature.

| Method | Type | Dataset | Reported Metric | Key Settings | Source | Researchers Found | Verification Status |
|---|---|---|---|---|---|---|---|
| Analytic Bayes Optimal Classifier (Upper Bound) | classical (oracle) | Repo 4- and 6-feature periodic phase-parity (`[0, 2*pi)^d`, `noise_flip=0.05`) | 0.950 population accuracy (ceiling) | Exact decision rule `signal >= 0` under 5% independent label flip noise | [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L8-L25) | 2 (R2, R3) | Verified (direct code read) |
| Tuned Raw-Coordinate RBF Kernel (Ridge / SVM) | classical | Closest published: 6 clinical datasets (AUROC); 9 tabular datasets (970 runs); synthetic XOR / QML suites | Clinical: QSVM minus RBF = -0.006 AUROC; Tabular: 0/29 quantum wins at alpha=0.05; Synthetic XOR: RBF ranked #1 (2.6 pp above tuned QK, exact gap unconfirmed) | Grid-tuned bandwidth (`gamma`) and regularization (`C` or `reg`) inside nested CV; raw Euclidean distance on `[0, 2*pi)^d` loses wraparound periodicity | Siraj B et al. (2026), arXiv:2611.05442; Kakavand et al. (2026), arXiv:2604.18837; Bhalgami (2026), arXiv:2610.42029; Bowles et al. (2024), arXiv:2403.07059 | 3 (R1, R2, R3) | Verified for main gaps and protocols; Bhalgami exact 2.6 pp XOR cell number Unverified |
| Periodic RBF / Trigonometric-Coordinate Kernel (`(cos x, sin x)`) | classical | Multidimensional periodic domains (torus `[0, 2*pi)^d`) | Lower approximation and generalization error than Euclidean RFF on periodic tasks (no exact repo score yet) | Maps `x -> (cos x, sin x)` before RBF or uses Index Set Fourier Series Features to preserve `2*pi` wraparound | Tompkins & Ramos (2019/2020), UAI 2019, arXiv:1805.04982 | 1 (R3) | Verified (method and qualitative superiority; local score pending pilot) |
| Classical Random Fourier Features (RFF) / Integer-Frequency Fourier Surrogate | classical | Synthetic QML regression and classification benchmarks; periodic Fourier targets | Matches or dequantizes standard-encoding VQCs and quantum kernels when spectrum is sampled or matched (no exact repo score yet) | Ridge/SVM on `cos(omega^T x + b)` or deterministic integer harmonics matching the VQC encoding spectrum `Omega` | Rahimi & Recht (2007), NeurIPS; Schreiber et al. (2023), arXiv:2206.11740; Landman et al. (2022), arXiv:2210.13200; Sweke et al. (2025), arXiv:2309.11647; Sahebi et al. (2025), arXiv:2505.15902 | 3 (R1, R2, R3) | Verified (theory and surrogate claims; local score pending pilot) |
| Tuned MLP / Standard Classical Suite | classical | `qml-benchmarks` (6 synthetic binary families, 160 datasets, incl. `hidden_manifold`, `two_curves`) | Consistently matches or outperforms 12 QML models (>90% on hardest `two_curves` per R3) | Grid-searched classical baselines under matched tuning budget | Bowles, Ahmed, Schuld (2024), arXiv:2403.07059 | 3 (R1, R2, R3) | Verified (main ranking); exact >90% `two_curves` figure Unverified |
| Data Re-uploading VQC | quantum | Synthetic 2D geometric tasks (circle, wavy lines); general multi-qubit VQC benchmarks | Up to 94% (wavy lines) and 97% (circle) best-run accuracy (vs default SVC 82%, NN 95% per R3) | Alternating data-encoding and variational rotation blocks (`L` layers) with optional multi-qubit entanglement; widens accessible Fourier frequencies `Omega` | Perez-Salinas et al. (2020), Quantum 4, 226, arXiv:1907.02085 (doi:10.22331/q-2020-02-06-226); Schuld, Sweke, Meyer (2021), arXiv:2008.08605 | 3 (R1, R2, R3) | Verified (94% to 97% accuracy milestones and Fourier theory); default SVC 82% / NN 95% Table 5 comparison Unverified |
| Fidelity Quantum Kernel (FQK / QSVM) | quantum | 6 clinical datasets (4 qubits); 9 tabular datasets; synthetic 4-feature XOR (`n=100`) | Clinical: -0.006 AUROC vs RBF; p=0.01 + 1,024 shots drops AUROC by 0.054 (95% CI 0.036 to 0.071); untuned bandwidth AUROC 0.48 to 0.59. Synthetic XOR: 69% exact, 63% at 1,024 shots, 55% at 1,024 shots + p=0.01 (per R3) | Tuned input scaling / bandwidth `c`; requires `O(n^2)` circuit evaluations; vulnerable to finite-shot concentration and Gram matrix indefiniteness | Havlicek et al. (2019), arXiv:1804.11326; Shaydulin & Wild (2022), arXiv:2111.05451; Siraj B et al. (2026), arXiv:2611.05442; Kakavand et al. (2026), arXiv:2604.18837; Bhalgami (2026), arXiv:2610.42029 | 3 (R1, R2, R3) | Verified (Siraj B exact AUROC numbers, Kakavand protocol, Bhalgami main findings); Bhalgami exact 69%/63%/55% XOR numbers Unverified |
| Projected Quantum Kernel (PQK) | quantum | Engineered quantum-label datasets (up to 30 qubits); 64 mixed tabular/synthetic datasets (over 20,000 models) | Engineered datasets: >20% accuracy advantage over best classical model; general benchmark: no consistent overall advantage over classical baselines | Projects quantum states via local 1-qubit Pauli reduced density matrices before an outer classical kernel (e.g., RBF); mitigates global fidelity concentration | Huang et al. (2021), Nat. Commun. 12, 2631, arXiv:2011.01938; Schnabel & Roth (2025), arXiv:2409.04406 (doi:10.1007/s42484-025-00273-5) | 3 (R1, R2, R3) | Verified (Huang >20% gap up to 30 qubits; Schnabel & Roth 64-dataset / >20,000-model study) |
| Variational / Trainable Quantum Embedding Kernel (QKT / VQK) | quantum | 8 real-world datasets (tabular, image, time series, graph); tabular breast cancer dataset | Competitive with RBF in noiseless simulation (Jiang & Otten); 0.968 balanced accuracy on breast cancer at ~2,000x compute overhead (Kakavand et al.) | Optimizes parameterized feature map via kernel-target alignment and parameter scaling; no finite-shot or hardware noise gains shown | Hubregtsen et al. (2022), arXiv:2105.02276; Jiang & Otten (2025), arXiv:2511.10831; Kakavand et al. (2026), arXiv:2604.18837 | 2 (R1, R2) | Verified |

For our pilot and main experiments, the official comparison set should consist of: (1) tuned raw-coordinate RBF ridge/SVM, (2) tuned periodic RBF on `(cos x, sin x)` coordinates, (3) a train-fitted classical Fourier / RFF surrogate matched to the encoding frequency spectrum, (4) the naive 1-layer VQC in [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L48-L78), (5) multi-layer data re-uploading VQC, and (6) bandwidth-tuned fidelity and projected quantum kernels.

---

## Methodological Pitfalls & Benchmarks

### Representative Benchmark Suites
- **`qml-benchmarks` (Bowles, Ahmed, Schuld, 2024, arXiv:2403.07059)**: Standard open-source suite covering 6 binary classification task families (linear separation, MNIST variants, bars and stripes, hidden manifolds, hyperplanes, and Fourier-defined two curves; 160 datasets total).
- **Large-scale QKM benchmarking suites (Schnabel & Roth, 2025, arXiv:2409.04406; Kakavand et al., 2026, arXiv:2604.18837; Siraj B et al., 2026, arXiv:2611.05442; Bhalgami, 2026, arXiv:2610.42029)**: Standardize nested cross-validation, matched hyperparameter budgets, statistical equivalence testing, and circuit-evaluation accounting across real tabular/clinical and synthetic XOR/quantum-generated datasets.
- **Engineered quantum-advantage benchmarks (Huang et al., 2021, arXiv:2011.01938; Havlicek et al., 2019, arXiv:1804.11326)**: Use labels generated directly from a quantum feature map or maximized geometric difference `g` to probe separation ceilings.

### Pitfalls and Criticisms from Prior Work
- **Fourier triviality and classical surrogate dequantization**: Because Pauli-encoded VQCs compute partial Fourier series (Schuld et al., 2021, arXiv:2008.08605), classical Fourier surrogates and RFF models can reproduce or match them without quantum execution (Schreiber et al., 2023, arXiv:2206.11740; Landman et al., 2022, arXiv:2210.13200; Sweke et al., 2025, arXiv:2309.11647; Sahebi et al., 2025, arXiv:2505.15902). For our task specifically, `cos(x_0 - x_1) * cos(x_2 - x_3)` expands into sparse integer harmonics on `[0, 2*pi)^d`, so beating a raw Euclidean RBF kernel (which breaks at the `0 / 2*pi` boundary) is not evidence of quantum advantage unless the quantum model also beats or is more sample-efficient than a periodic RBF and a train-fitted Fourier surrogate. Similarly, on binary parity tasks (5 to 10 qubits), Kim et al. (2026, arXiv:2605.11213) found that gains stem from parity basis discovery rather than quantum inference, enabling classical shadow deployment.
- **Unfair bandwidth and hyperparameter tuning**: Untuned quantum kernels can drop to near-chance AUROC (0.48 to 0.59 in Siraj B et al., 2026, arXiv:2611.05442), while tuning kernel bandwidth alone adds +0.120 accuracy on synthetic data and +0.339 on real data (Bhalgami, 2026, arXiv:2610.42029), exceeding typical quantum-vs-classical gaps. Conversely, comparing tuned quantum models against untuned classical baselines or cherry-picking best quantum runs produces false advantages (Bowles et al., 2024, arXiv:2403.07059). Preprocessing and bandwidth tuning must occur strictly inside each CV fold on matched budgets.
- **Entanglement is often unnecessary**: Bowles et al. (2024, arXiv:2403.07059) showed that removing entangling gates often matches or improves small-scale QML accuracy; any multi-qubit entangling ansatz should therefore include an unentangled ablation.
- **Finite-shot sampling dominates realistic gate noise, and naive global damping masks noise**: Both Siraj B et al. (2026, arXiv:2611.05442) and Bhalgami (2026, arXiv:2610.42029) report that finite-shot estimation error degrades accuracy significantly more than realistic depolarizing gate noise (`p <= 0.01`). Critically, the starter baseline in [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L71-L74) models noise as global probability damping `p0 = 0.5 + (1 - depol_p)**n_qubits * (p0 - 0.5)`. Under exact evaluation (`shots=None`), this preserves the sign of `p0 - 0.5` and leaves hard classification accuracy unchanged, which is unrealistic compared to gate-level local depolarizing noise. Experiments must ablate finite shots (`shots=256, 1024`) separately from gate-level depolarizing noise (`p=0.005` to `0.01`).
- **Exponential kernel concentration, Gram matrix indefiniteness, and noise-induced barren plateaus**: High expressivity, global measurements, entanglement, and local Pauli noise cause quantum kernel values to concentrate exponentially (Thanasilp et al., 2024, arXiv:2208.11060; Wang et al., 2024/2025, arXiv:2401.17526; Miroszewski et al., 2024, arXiv:2407.15776) and flatten VQC gradients with depth (Wang et al., 2021, arXiv:2007.14384). Under finite shots and noise, empirical quantum Gram matrices also lose positive semi-definiteness (PSD), destabilizing kernel solvers unless repaired (Hubregtsen et al., 2022, arXiv:2105.02276; Bhalgami, 2026, arXiv:2610.42029).
- **Trainability versus classical simulability trade-off and misleading runtime metrics**: Architectures provably free of barren plateaus frequently operate in polynomially sized classically simulable subspaces (Cerezo et al., 2023, arXiv:2312.09121). Furthermore, simulator wall-clock time misrepresents hardware cost; resource reporting must track qubit count, circuit depth, two-qubit gates, shot count, and total circuit evaluations (`O(n^2)` for kernel matrices) (Bhalgami, 2026, arXiv:2610.42029; Kakavand et al., 2026, arXiv:2604.18837).
- **Failure modes of naive global fidelity kernels and large Hilbert spaces**: Exponentially large Hilbert spaces yield poor generalization without low-dimensional RKHS alignment (Kubler et al., 2021, arXiv:2106.03747; Huang et al., 2021, arXiv:2011.01938). On tabular data, existing quantum feature maps often produce eigenspectra that are either too flat or too concentrated compared to RBF (Kakavand et al., 2026, arXiv:2604.18837).

---

## Known Approaches

The following variations are well-established in the literature and should be treated as standard toolkit choices rather than novel contributions during ideation:

- **Input scaling / kernel bandwidth tuning**: Multiplying raw features by a tunable scalar `c` before angle encoding to align the kernel spectrum and prevent exponential concentration (Shaydulin & Wild, 2022, arXiv:2111.05451; Canatar et al., 2023, arXiv:2206.06686; Bhalgami, 2026, arXiv:2610.42029).
- **Multi-layer data re-uploading and circuit depth/entanglement sweeps**: Repeating encoding and variational layers (`L` layers) with circular/linear CNOT or CZ entanglement to enlarge the accessible Fourier spectrum, trading off expressivity against gate noise (Perez-Salinas et al., 2020, arXiv:1907.02085; Schuld et al., 2021, arXiv:2008.08605; Jerbi et al., 2023, arXiv:2110.13162).
- **Projected Quantum Kernels (PQK) and observable selection**: Measuring local 1-qubit Pauli expectations (e.g., X, Y, Z reduced density matrices) and feeding them into an outer classical RBF/Gaussian kernel with tuned length scale and regularization (Huang et al., 2021, arXiv:2011.01938; Schnabel & Roth, 2025, arXiv:2409.04406).
- **Trainable Quantum Embedding Kernels (QKT / KTA)**: Optimizing feature-map variational angles via kernel-target alignment and parameter scaling (Hubregtsen et al., 2022, arXiv:2105.02276; Jiang & Otten, 2025, arXiv:2511.10831).
- **Trainable classical readout scaling / bias under damping**: Adding a trainable post-measurement scale and shift to compensate for noise-induced expectation contraction, converting damping bias into sampling variance (Nguyen et al., 2026, arXiv:2610.01466).
- **PSD repair and diagonal error mitigation for noisy quantum kernels** *(added by synthesizer)*: Applying eigenvalue thresholding (`R-THR`), SDP projection (`R-SDP`), diagonal ridge regularization, or diagonal survival-probability mitigation (`M-SINGLE`, `M-MEAN`) to restore positive semi-definiteness of finite-shot/noisy Gram matrices (Hubregtsen et al., 2022, arXiv:2105.02276; Bhalgami, 2026, arXiv:2610.42029).
- **Shot-frugal and stochastic VQC optimization under finite shots** *(added by synthesizer)*: Treating finite-shot parameter-shift gradients as SGD (Sweke et al., 2020, arXiv:1910.01155), adaptive per-derivative shot allocation such as iCANS (Kubler et al., 2020, arXiv:1909.09083), and two-point SPSA to avoid `O(P)` circuit evaluations per step under shot noise.
- **Periodic classical feature maps and Fourier controls**: Applying RBF on `(cos x, sin x)` coordinates, Index Set Fourier Series Features (Tompkins & Ramos, 2019/2020, arXiv:1805.04982), or frequency-matched RFF / trigonometric ridge regression (Rahimi & Recht, 2007; Landman et al., 2022, arXiv:2210.13200).

---

## 조사 기록

- **Synthesis date**: 2026-12-01.
- **Summary of search queries by researcher**:
  - **Researcher 1 (`claude/opus`)**: 15 queries covering QML benchmarking (Bowles et al., 2025/2026 tabular and clinical benchmarks), Fourier encoding theory (Schuld et al.), classical surrogates and RFF dequantization (Schreiber et al., Landman et al., Sweke et al.), projected kernels (Huang et al.), exponential concentration (Thanasilp et al.), barren plateaus (Wang et al.), bandwidth tuning (Shaydulin & Wild), finite-shot/depolarizing noise robustness, inductive bias (Kubler et al.), explicit models (Jerbi et al.), and parity learnability.
  - **Researcher 2 (`agy/neon`)**: 21 queries covering the core QML benchmarking, Fourier/RFF surrogate, PQK, concentration, NIBP, bandwidth, and KTA literature, plus targeted lookups on shot estimation in quantum kernels (Miroszewski et al., arXiv:2407.15776), noisy quantum kernel power characterization (Wang et al., arXiv:2401.17526), classical simulability vs barren plateaus (Cerezo et al., arXiv:2312.09121), and direct inspection of [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L8-L25).
  - **Researcher 3 (`codex/sol`)**: 13 queries focusing on empirical accuracy numbers across synthetic XOR/circle/wavy-lines/two-curves benchmarks (Bhalgami 2026, Bowles et al. 2024, Perez-Salinas et al. 2020, Huang et al. 2021, Schnabel & Roth 2025), periodic kernels on tori (Tompkins & Ramos 2020), RFF dequantization for classification (Sahebi et al. 2025), discrete parity leads, and direct inspection of the generator and noise/RBF code in [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L8-L105).
  - **Synthesizer additions & verification searches**: Verified 15 single-researcher and numerical claims via web search, read [vqc_baseline.py](file://<repo>/src/vqc_baseline.py) directly, and filled two missed sub-topics: (1) finite-shot VQC optimization (Sweke et al., 2020, arXiv:1910.01155; Kubler et al., 2020, arXiv:1909.09083; SPSA) and (2) PSD repair and error mitigation for indefinite finite-shot/noisy quantum kernel matrices (Hubregtsen et al., 2022, arXiv:2105.02276; Bhalgami, 2026, arXiv:2610.42029).
- **Discrepancies, citation corrections, and resolutions**:
  - **Task definition grounding**: R1 did not inspect [vqc_baseline.py](file://<repo>/src/vqc_baseline.py) and assumed periodic parity was a single full-product term of all 4 to 6 inputs (`3^n <= 729` grid); R2 and R3 read the file and correctly identified the target as `cos(x_0 - x_1) * cos(x_2 - x_3)` (plus `0.5 * cos(x_4 - x_5)` for 6 features) with 5% label flip noise (Bayes ceiling 0.95). Resolved by reading [vqc_baseline.py](file://<repo>/src/vqc_baseline.py) directly.
  - **Broken / rate-limited DOIs**: R3's `doi:10.1103/PhysRevA.103.032430` failed controller lookup due to trailing markdown text; replaced with verified `arXiv:2008.08605`. `doi:10.1038/s41467-021-22539-9` hit HTTP 429; replaced with verified `arXiv:2011.01938`. `doi:10.1007/s42484-025-00273-5` (Schnabel & Roth, 2025) hit HTTP 429; verified via web search and paired with `arXiv:2409.04406`. `doi:10.1109/NQComp68334.2026.11497688` (R3's IEEE discrete parity lead) hit HTTP 429 and remained unopenable/unverified, so it was excluded from the baseline table.
  - **Author/year normalizations**: `arXiv:2511.10831` first author verified as Yuhan Jiang (with Matthew Otten); `Tompkins & Ramos` published at UAI 2019 (PMLR 2020, `arXiv:1805.04982`); `arXiv:2605.11213` (listed as unverified by R1) was verified as Kim et al. (2026) and integrated into pitfalls.
  - **Unverified snippet numbers downgraded or removed from main claims**: Unverified numerical figures from R1 (Grant et al. 95%/96.5%; Bose & Faryad 76% -> 39%; Du et al. 55% MLP parity; Kakavand snippet 0.830/0.825; Nguyen exact 1.5 vs 33 point gaps; Coyle PDF thesis claim; unopened Kappen arXiv:1803.11278) and unconfirmed table cell digits from R3 (Bhalgami 2.6 pp / 69% / 63% / 55%; Bowles >90% two-curves; Perez-Salinas Table 5 82% SVC / 95% NN) were explicitly flagged as `Unverified` or excluded from verified baseline claims. Conversely, Siraj B et al. (arXiv:2611.05442) exact AUROC figures (-0.006, 0.054 drop, 0.48 to 0.59 untuned) and Huang et al. (>20% gap up to 30 qubits) were independently verified.


## 인용 확인 (제어기가 arXiv와 Crossref에서 직접 조회)

| 인용 | 조회 결과 | 제목 | 첫 저자 | 연도 |
|---|---|---|---|---|
| arXiv:1803.11278 | 있음 | Learning quantum models from quantum or classical data | Hilbert J Kappen | 2018 |
| arXiv:1804.11326 | 있음 | Supervised learning with quantum enhanced feature spaces | Vojtech Havlicek | 2018 |
| arXiv:1805.04982 | 있음 | Index Set Fourier Series Features for Approximating Multi-dimensional Periodic Kernels | Anthony Tompkins | 2018 |
| arXiv:1907.02085 | 있음 | Data re-uploading for a universal quantum classifier | Adrián Pérez-Salinas | 2019 |
| arXiv:1909.09083 | 있음 | An Adaptive Optimizer for Measurement-Frugal Variational Algorithms | Jonas M. Kübler | 2019 |
| arXiv:1910.01155 | 있음 | Stochastic gradient descent for hybrid quantum-classical optimization | Ryan Sweke | 2019 |
| arXiv:2007.14384 | 있음 | Noise-Induced Barren Plateaus in Variational Quantum Algorithms | Samson Wang | 2020 |
| arXiv:2008.08605 | 있음 | The effect of data encoding on the expressive power of variational quantum machine learning models | Maria Schuld | 2020 |
| arXiv:2011.01938 | 있음 | Power of data in quantum machine learning | Hsin-Yuan Huang | 2020 |
| arXiv:2105.02276 | 있음 | Training Quantum Embedding Kernels on Near-Term Quantum Computers | Thomas Hubregtsen | 2021 |
| arXiv:2106.03747 | 있음 | The Inductive Bias of Quantum Kernels | Jonas M. Kübler | 2021 |
| arXiv:2110.13162 | 있음 | Quantum machine learning beyond kernel methods | Sofiene Jerbi | 2021 |
| arXiv:2111.05451 | 있음 | Importance of Kernel Bandwidth in Quantum Machine Learning | Ruslan Shaydulin | 2021 |
| arXiv:2206.06686 | 있음 | Bandwidth Enables Generalization in Quantum Kernel Models | Abdulkadir Canatar | 2022 |
| arXiv:2206.11740 | 있음 | Classical surrogates for quantum learning models | Franz J. Schreiber | 2022 |
| arXiv:2208.11060 | 있음 | Exponential concentration in quantum kernel methods | Supanut Thanasilp | 2022 |
| arXiv:2210.13200 | 있음 | Classically Approximating Variational Quantum Machine Learning with Random Fourier Features | Jonas Landman | 2022 |
| arXiv:2309.11647 | 있음 | Potential and limitations of random Fourier features for dequantizing quantum machine learning | Ryan Sweke | 2023 |
| arXiv:2312.09121 | 있음 | Does provable absence of barren plateaus imply classical simulability? | M. Cerezo | 2023 |
| arXiv:2401.17526 | 있음 | Power Characterization of Noisy Quantum Kernels | Yabo Wang | 2024 |
| arXiv:2403.07059 | 있음 | Better than classical? The subtle art of benchmarking quantum machine learning models | Joseph Bowles | 2024 |
| arXiv:2407.15776 | 있음 | In Search of Quantum Advantage: Estimating the Number of Shots in Quantum Kernel Methods | Artur Miroszewski | 2024 |
| arXiv:2409.04406 | 있음 | Quantum Kernel Methods under Scrutiny: A Benchmarking Study | Jan Schnabel | 2024 |
| arXiv:2505.15902 | 있음 | On Dequantization of Supervised Quantum Machine Learning via Random Fourier Features | Mehrad Sahebi | 2025 |
| arXiv:2511.10831 | 있음 | A Versatile Variational Quantum Kernel Framework for Non-Trivial Classification | Jiang Yuhan | 2025 |
| arXiv:2604.18837 | 있음 | Benchmarking Quantum Kernel Support Vector Machines Against Classical Baselines on Tabular Data: A Rigorous Empirical Study with Hardware Validation | Siavash Kakavand | 2026 |
| arXiv:2605.11213 | 있음 | Quantum Parity Representations: Learnable Basis Discovery, Encoders, and Shadow Deployment | Sang Hyub Kim | 2026 |
| arXiv:2610.01466 | 있음 | Zero- Versus Infinite-Temperature Damping in Variational Quantum Circuits: Feature Scale, Sampling Cost, and Frame Gauge | Vu-Quoc-Minh Nguyen | 2026 |
| arXiv:2610.42029 | 있음 | Empirical Evaluation of Quantum Kernel Methods for Classification: A Comparative Study with Classical Kernels | Ronak Bhalgami | 2026 |
| arXiv:2611.05442 | 있음 | Matched but Not Better: An Equivalence-Tested Benchmark of Quantum Machine Learning on Six Clinical Datasets and the QML-Health-READY Reporting Framework | Mohammed Siraj B | 2026 |
| doi:10.1007/s42484-025-00273-5 | 조회 실패 (429) | | | |
| doi:10.1038/s41467-021-22539-9 | 조회 실패 (429) | | | |
| doi:10.1103/PhysRevA.103.032430 | 있음 | Effect of data encoding on the expressive power of variational quantum-machine-learning models | Schuld | 2021 |
| doi:10.1109/NQComp68334.2026.11497688 | 있음 | Empirical Analysis of Quantum vs. Classical Kernels | Shreyas | 2026 |
| doi:10.22331/q-2020-02-06-226 | 있음 | Data re-uploading for a universal quantum classifier | Pérez-Salinas | 2020 |

같은 프로젝트의 지난 실행에서 버려진 것:
없음 (이 프로젝트의 첫 실행)

후보:
### Candidate Proposals (Diverger 2: Classical Fourier Surrogate and Falsification Control Perspective)

---

#### `D2_A`
- **title**: Phase-Invariant Group-Sparse 1-Bit Compressed Sensing Surrogate on the Discrete Torus
- **mechanism**:
  - **Mathematical structure**: Abstract the periodic phase-correlation task on `[0, 2*pi)^d` as 1-bit compressed sensing on a Bounded Orthonormal System (the discrete integer Fourier lattice `Omega_1 = {-1, 0, 1}^d`, matching the exact frequency support of 1-layer Pauli-encoded VQCs). In `src/vqc_baseline.py`, the true signal has only 2 active real cosine modes out of 81 (`d=4`) and 3 active modes out of 729 (`d=6`), while `N_train <= 200` places `d=6` firmly in the underdetermined regime (`N_train < 3^6`).
  - **Implementation (NumPy/SciPy only)**: Construct the paired harmonic design matrix `Phi(x)` of `(cos(w^T x), sin(w^T x))` for all non-zero antipodal frequency pairs `w in (Omega_1 \ {0}) / {+1, -1}` (40 pairs for `d=4`, 364 pairs for `d=6`, zero prior knowledge of which coordinates interact). Minimize the phase-invariant Group-L1 (L2,1) regularized logistic loss:
    `L(a, b, c) = (1/N) sum_i log(1 + exp(-y_i (c + sum_w (a_w cos(w^T x_i) + b_w sin(w^T x_i))))) + lambda sum_w sqrt(a_w^2 + b_w^2)`
    using FISTA (accelerated proximal gradient) with exact 2D block soft-thresholding `prox(u_w) = max(0, 1 - eta*lambda / ||u_w||_2) u_w`. Because the target is a sign function with 5% label flips, logistic loss avoids the outlier sensitivity of squared loss, and the L2,1 group norm enforces frequency sparsity without biasing toward cosine over sine. Tune `lambda` strictly inside training-fold cross-validation.
- **Difference from Known Approaches**: Known classical Fourier surrogates (Schreiber et al., arXiv:2206.11740; Landman et al., arXiv:2210.13200; Sweke et al., arXiv:2309.11647; Tompkins & Ramos, arXiv:1805.04982) rely on continuous Random Fourier Features (RFF) or isotropic L2 ridge regression. Continuous RFF wastes capacity on non-integer frequencies that break `2*pi`-periodicity, while L2 Fourier ridge spreads variance isotropically across all 729 modes at `d=6` when `N_train <= 200`. Group-sparse 1-bit compressed sensing on the exact discrete torus lattice achieves sparse harmonic recovery in the `N < P` regime and provides a strict dequantization ceiling on the same frequency set accessible to Pauli-encoded VQCs.
- **pilot_setup**: `d=4` and `d=6`, `N_train in {60, 120, 200}`, `N_val = 100`, 3 seeds, 5-fold inner CV over a log-spaced grid of 8 `lambda` values. Compare directly against tuned raw RBF, tuned periodic RBF on `(cos x, sin x)`, and isotropic L2 Fourier ridge on the identical `Omega_1` basis. Runtime is under 1 second per seed on CPU.
- **kill_if**: Discard `D2_A` as a superior classical surrogate if its validation accuracy at `d=6, N_train <= 200` fails to exceed both tuned periodic RBF on `(cos x, sin x)` and isotropic L2 Fourier ridge on `Omega_1` by at least 3 percentage points across 3 seeds.
- **Failure risks**:
  - *Over-regularization or slow FISTA convergence*: Mitigated by Lipschitz step-size bound `1 / (0.25 * ||Phi||_2^2 / N)` and adaptive restart.
  - *Pitfall avoidance (unfair tuning / Fourier triviality)*: `lambda` is tuned strictly inside the training fold on a budget matched to classical RBF and quantum candidates; the model uses the full `Omega_1` lattice with no knowledge of the target interaction pairs, preventing data leakage while directly testing whether any quantum candidate beats sparse classical harmonic recovery.

---

#### `D2_B`
- **title**: Elementary-Symmetric (ANOVA) Torus Kernel with Noise-Matched Spectral Weighting
- **mechanism**:
  - **Mathematical structure**: Transfer functional ANOVA and noise-semigroup harmonic analysis on the torus `T^d` (analogous to the Bonami-Beckner / Ornstein-Uhlenbeck semigroup). Define the per-coordinate rank-2 circular kernel `z_j(x, x') = cos(x_j - x'_j) = cos(x_j)cos(x'_j) + sin(x_j)sin(x'_j)`. Its `w`-th elementary symmetric polynomial:
    `K_w(x, x') = e_w(z_1, ..., z_d) = sum_{1 <= j_1 < ... < j_w <= d} prod_{r=1}^w cos(x_{j_r} - x'_{j_r})`
    is strictly positive semidefinite (Schur product theorem) and its RKHS is the exact span of all integer Fourier modes of Hamming weight `||w||_0 = w` (dimension `C(d, w) 2^w`). Crucially, all `K_0, ..., K_d` are computed simultaneously in `O(d^2)` operations per sample pair via the dynamic programming recurrence `e_w^(j) = e_w^(j-1) + z_j e_(w-1)^(j-1)`, without ever forming the `3^d` explicit basis.
  - **Implementation (NumPy/SciPy only)**: Form the order-weighted kernel `K_alpha(x, x') = sum_{w=0}^d alpha_w K_w(x, x')` (`alpha_w >= 0`) and solve kernel ridge / logistic classification. Use two controlled variants: (1) **Learned ANOVA weights**, where the `d+1` non-negative weights `alpha_w` are fitted on the training fold via centered Kernel Target Alignment (non-negative least squares via `scipy.optimize.nnls`, 5 to 7 parameters total), and (2) **Depolarizing-Semigroup Control**, where `alpha_w = (1 - p_eff)^w` explicitly models how local depolarizing noise attenuates weight-`w` Pauli/Fourier modes (such as the weight-4 target `cos(x_0 - x_1) cos(x_2 - x_3)`) exponentially faster than weight-2 modes.
- **Difference from Known Approaches**: Known periodic kernels (Tompkins & Ramos, arXiv:1805.04982; periodic RBF `exp(-gamma sum_j (1 - cos(x_j - x'_j)))`) tie all interaction orders together through a single bandwidth `gamma` whose Fourier spectrum decays via modified Bessel functions, causing either under-weighting of weight-4 interactions (small `gamma`) or kernel concentration (large `gamma`). The Elementary-Symmetric ANOVA Torus Kernel decouples Hamming interaction orders `w = 0..d` in `O(d^2)` time, remains strictly PSD, and serves as both a strong classical kernel and an analytical falsification model for local depolarizing noise on quantum kernels.
- **pilot_setup**: `d=4` and `d=6`, `N_train in {100, 200}`, `N_val = 100`, 3 seeds. Tune ridge regularization `reg` via 5-fold inner CV; fit `alpha_w` strictly inside each training fold. Evaluate the depolarizing-semigroup curve `alpha_w = (1 - p_eff)^w` across `p_eff` matched to gate-level `p in {0.0, 0.005, 0.01}` to test whether it predicts the accuracy drop of noisy quantum kernels.
- **kill_if**: Discard `D2_B` if the learned ANOVA Torus Kernel neither outperforms tuned periodic RBF on `(cos x, sin x)` at `d=4, 6` nor correlates monotonically (Spearman rho > 0.8) with the weight-4 vs. weight-2 degradation of noisy quantum kernels under gate-level depolarizing noise `p in [0.005, 0.02]`.
- **Failure risks**:
  - *Overfitting `alpha_w` on small `N_train`*: Mitigated because `alpha_w` has only `d+1 <= 7` non-negative parameters regularized by simplex normalization (`sum_w alpha_w = 1`) and fitted strictly inside CV folds.
  - *Pitfall avoidance (kernel concentration, PSD indefiniteness, and naive global damping)*: Unlike empirical finite-shot quantum Gram matrices (Bhalgami, arXiv:2610.42029), `K_alpha` is guaranteed PSD by construction; unlike the starter baseline's global damping factor `(1 - p)^n` in `src/vqc_baseline.py`, the semigroup parameterization `alpha_w = (1 - p_eff)^w` captures differential weight-dependent attenuation that actually alters the decision boundary.

---

#### `D2_C`
- **title**: Single-Batch Walsh-Hadamard Parity-Correlator Quantum Classifier with Unentangled Falsification Control
- **mechanism**:
  - **Mathematical structure**: Bridge quantum parity readout and classical Walsh-Hadamard harmonic analysis. Instead of measuring only `Z_0` (naive VQC in `src/vqc_baseline.py`, 1 effective parameter), `O(N^2)` fidelity overlaps (FQK, prone to shot concentration and indefinite Gram matrices), or `3n` Pauli bases (PQK), prepare a shallow phase-encoding circuit `U(x; theta)` (`H^n -> prod_q R_Z(x_q) -> shallow CNOT entangler -> prod_q R_Y(theta_q)`) and sample bitstrings `b in {0, 1}^n` in the computational basis once per input using `S` shots.
  - **Implementation (PennyLane or Qiskit + NumPy)**: From a single `S`-shot histogram `p_hat(b | x)`, apply the Fast Walsh-Hadamard Transform (FWHT) to extract all `2^n - 1` multi-qubit `Z`-parity expectations `mu_hat_S(x) = <Z_S>` simultaneously (15 features for `n=4`, 63 features for `n=6`) with zero additional circuit evaluations. Train a classical L1- or L2-regularized logistic readout directly on the noisy/finite-shot feature vector `mu_hat(x)` (optionally keeping `theta` fixed at a shallow symmetric setting or optimizing a handful of shared angles via SPSA / coordinate search on the training fold). Simulate realistic **gate-level** single- and two-qubit depolarizing channels (`p in {0.005, 0.01}`, `_noisy`) via PennyLane `default.mixed` or density-matrix evolution in NumPy, rather than the starter baseline's global probability damping. Log full `resources.json` (`n_qubits`, `depth`, `two_qubit_gates`, `shots`, plus total circuit evaluations `N_train + N_val`).
- **quantum_rationale**: A shallow entangling layer before computational-basis measurement rotates multi-qubit phase differences `cos(x_i - x_j)` into simultaneously observable `Z`-parity correlators extracted via FWHT from a single `S`-shot batch per sample, avoiding the `O(N^2)` circuit cost and Gram matrix indefiniteness of fidelity quantum kernels.
- **Difference from Known Approaches**: Standard VQCs read out a single local observable (requiring deep re-uploading layers), PQKs measure `3n` separate 1-qubit reduced density matrices (losing direct multi-qubit parity observables and requiring `3n` circuits per sample), and FQKs require `O(N^2)` circuits and PSD repair (Hubregtsen et al., arXiv:2105.02276; Bhalgami, arXiv:2610.42029). Using FWHT on a single computational-basis shot batch extracts all weight-`k` parity correlators in `O(N)` circuits and pairs directly with a 0-CNOT unentangled ablation to isolate entanglement's true contribution.
- **pilot_setup**: `n=4` and `n=6` qubits, `N_train = 120`, `N_val = 100`, 3 seeds; exact (`shots=None`), finite-shot (`shots=256, 1024`), and gate-level depolarizing noise (`p=0.005, 0.01`, `_noisy`). Mandatory controls on identical splits: (1) 0-CNOT unentangled circuit with identical FWHT readout, (2) naive 1-layer VQC, and (3) `D2_A` / `D2_B` classical surrogates. Emit `resources.json` for every quantum configuration.
- **kill_if**: Discard `D2_C` as a useful quantum method if the entangled circuit fails to beat its own 0-CNOT unentangled FWHT ablation by at least 5 percentage points in exact simulation, OR if its accuracy drops below tuned periodic RBF at `shots=1024, p=0.01` (`_noisy`) on `n=4` and `n=6`.
- **Failure risks**:
  - *High variance of high-weight parity correlators under finite shots and gate noise*: Each `<Z_S>` has shot variance `<= 1/S` while gate noise damps weight-`|S|` correlators exponentially; mitigated by L1/L2 shrinkage in the classical readout trained under matched shot/noise statistics and by keeping circuit depth minimal (1 entangling layer).
  - *Pitfall avoidance (unnecessary entanglement, naive global damping, misleading runtime)*: Directly addresses Bowles et al. (arXiv:2403.07059) and Kim et al. (arXiv:2605.11213) via the mandatory 0-CNOT ablation; replaces `vqc_baseline.py`'s sign-preserving global damping with gate-level depolarizing noise; separates shot noise (`shots=256, 1024`) from gate noise (`p=0.005, 0.01`) in ablations; and reports exact circuit evaluation counts alongside `resources.json`.


후보마다 다음을 따진다.
- 개연성: 트랙 A 후보면 효과가 있을 근거(양자 방법이면 양자 접근의 근거와, 같은 문제를 고전적으로 쉽게 흉내 낼 수 있는지), 트랙 B 후보면 속도·메모리 개선의 근거와 정확도를 지킬 수 있는지, 트랙 C 후보면 정리가 참일 개연성과 의미
- SoTA Baselines 대비 차별성, Known Approaches와 겹치는지, Methodological Pitfalls에 지적된 함정(이미 비판받은 설정이나 비현실적 가정)을 그대로 밟지 않는지
- 실패 위험과 파일럿으로 확인할 수 있는지. kill_if와 이를 시험할 반증 대조군이 구체적이고 실제로 잴 수 있는지
- 지난 실행에서 버려진 것과 같은 아이디어인지. 같다면 그때의 이유를 피하는 방법이 있는지

그리고 판정을 하나 고른다.
- accept: 이대로 파일럿에 올릴 만하다
- revise: 고치면 쓸 만하다. 무엇을 어떻게 고쳐야 하는지 request에 구체적으로 적는다
- reject: 고쳐도 가망이 없다
이번이 마지막 판정이다. revise는 쓸 수 없다. 완벽하지 않아도 지금 내용으로 accept나 reject를 정한다.

출력 끝에 아래 형식의 ```json 블록을 하나 둔다. 모든 후보를 빠짐없이 넣는다.
```json
{"verdicts": [{"id": "D1_A", "verdict": "accept|revise|reject", "reason": "한두 줄", "request": "revise일 때만"}]}
```


## 너의 답

# Critique of Diverger 2's candidates (round 1, final verdicts)

I tried to run a quick numpy check of D2_C's feature span, but the permission mode denied it. The D2_C analysis below is therefore an analytic argument and has not been checked numerically. A pilot can check it in seconds.

## D2_A: group-sparse logistic regression on the Ω₁ = {-1,0,1}^d Fourier lattice

**Plausibility: high.** The target is cos(x0−x1)·cos(x2−x3) = ½[cos(x0−x1+x2−x3) + cos(x0−x1−x2+x3)]. Both frequencies lie in Ω₁. At d=6 the extra 0.5·cos(x4−x5) term also lies in Ω₁. The target is therefore exactly 2 or 3 active cosine pairs, and sign(signal) is the best possible classifier (Bayes rule). A sparse logistic model in this basis should come close to the 0.95 ceiling. At d=6, N≤200 is fewer samples than the 364 candidate frequency pairs, which is the regime where sparsity should help over L2 ridge and periodic RBF.

**Differentiation and pitfalls:**
- This is the train-fitted Fourier surrogate that the pitfalls section asks for.
- It uses the same frequency set a single-angle-encoded VQC can reach. That makes it a fair dequantization ceiling: the best accuracy a classical model gets on the frequencies the quantum model can use.
- It needs no knowledge of which coordinates interact.
- One caveat: choosing Ω₁ is itself an inductive bias that matches the data generator. The report should state that plainly. The same bias also favours the quantum encodings, so it is not leakage.

**Kill criterion:** concrete and measurable, a 3 percentage-point (pp) margin at d=6 over periodic RBF and L2 Fourier ridge, across 3 seeds. Cost is under a second per run. Even if the kill fires, the L2 ridge it was compared against remains useful as a control.

## D2_B: ANOVA torus kernel built from elementary symmetric polynomials

**The kernel itself is sound.** It is positive semidefinite by the Schur product theorem, each order w spans the modes of Hamming weight w, and the O(d²) recurrence is correct.

**Why it doesn't add enough:**
- **Mostly redundant with D2_A.** It is a second classical surrogate over the same Ω₁ basis, and the iteration budget is only 4. Fitting its order weights by kernel-target alignment will mostly just pick out order 4 (plus order 2 at d=6). It answers the same question D2_A answers.
- **The noise-prediction half is not testable here.**
  - Its kill_if needs noisy quantum *kernels*, and none of this diverger's candidates builds one (D2_C is a parity-feature classifier).
  - A Spearman ρ > 0.8 computed over 2–4 noise levels in p ∈ [0.005, 0.02] carries almost no statistical meaning.
  - The mapping α_w = (1−p)^w assumes Pauli weight equals Fourier Hamming weight. That only holds for unentangled product encodings.
- **The kill_if is too easy to pass.** It reads "neither … nor", so either clause alone saves the candidate.

## D2_C: single-batch Walsh-Hadamard parity-correlator classifier

**Plausibility: mixed. The stated quantum rationale is partly wrong.**

**What the features are.** The circuit is H, then RZ(x), then CNOTs, then RY(θ), then a Z-basis measurement. CNOT is a Clifford gate (it maps Pauli strings to Pauli strings). On the phase-encoded product state, single-qubit expectations are I→1, X→cos x_q, Y→sin x_q, Z→0. So every parity feature is a fixed linear combination of trig monomials ∏_{q∈S} cos/sin(x_q).

**What follows from that:**
- The features can be computed classically in closed form. The model is dequantized by construction, meaning its exact output can be reproduced classically. Quantum execution adds only shot and gate noise, so at best it matches a classical trig-feature model on a subset of D2_A's basis.
- **The entanglement ablation is confounded.**
  - Without CNOTs, an RY-then-Z readout touches only X and Z per qubit. The features are then pure cos-products. The target is not even in each x_q separately (flipping x0 → −x0 changes it), so it cannot be represented.
  - With CNOTs, X_c Z_t conjugates to ±Y_c Y_t, so sin·sin terms can appear depending on θ.
  - Any "entangled beats unentangled by ≥5 pp" result would therefore measure the missing Y basis, not entanglement. A fair unentangled control needs per-qubit X/Y basis choice, for example adding an RX or S gate.
  - At θ = π/2 on every qubit, the entangled and unentangled feature sets are the same set up to a permutation (CNOT maps X-strings onto X-strings), so the gap is exactly 0.
- **Representability depends on θ.** With fixed θ and only 2ⁿ−1 features, whether the four target monomials (c0c1c2c3, c0c1s2s3, s0s1c2c3, s0s1s2s3; c = cos, s = sin) fall in the feature span is not guaranteed. An exact-simulation least-squares fit, R² of the target against the features, checks this in seconds.

**Why accept anyway:**
- It is cheap: O(N) circuits and one shot batch per input.
- It covers what the evaluation contract and the spec ask of a quantum candidate: gate-level depolarizing noise kept separate from shot noise, `resources.json`, and circuit-evaluation counts.
- A clean "no advantage over D2_A" outcome is an acceptable result under the spec.

**Conditions for the builder and the auditors:**
1. Before reporting any result, compute the exact-simulation R² of the target against the features for the chosen θ.
2. Add an unentangled control with an X/Y basis readout.
3. Do not read any entangled-vs-unentangled gap as an entanglement effect unless that fair control also loses.

```json
{"verdicts": [
{"id": "D2_A", "verdict": "accept", "reason": "Target is exactly 2-3 active cosine pairs in the Ω₁ lattice, so group-sparse logistic regression is the strongest fair classical ceiling on the same frequencies a 1-layer Pauli-encoded VQC can reach; cheap, tuned inside CV, and its kill_if is concrete and measurable."},
{"id": "D2_B", "verdict": "reject", "reason": "Redundant second classical surrogate over the same Ω₁ basis as D2_A within a 4-iteration budget; its noise-prediction clause needs noisy quantum kernels no candidate here produces, Spearman over 2-4 noise levels means little, and the disjunctive kill_if is too easy to pass."},
{"id": "D2_C", "verdict": "accept", "reason": "Cheap quantum candidate that covers gate-level noise, shots and resources.json, but its features are classically computable trig monomials and its 0-CNOT ablation confounds entanglement with the missing Y basis; the builder must check exact-simulation target R² for the chosen θ and add an unentangled control with an X/Y basis readout before any entanglement claim."}
]}
```


