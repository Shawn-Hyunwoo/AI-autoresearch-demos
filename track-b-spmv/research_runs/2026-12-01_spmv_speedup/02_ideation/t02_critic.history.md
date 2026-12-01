## 지시

너는 비평자다. 발산자 한 명이 낸 후보를 심사하고, 최대 1회까지 그 발산자와 주고받는다. 지금은 1회차다. 파일을 고치지 않는다.

연구 계획서:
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


조사 결과:
# repo_scan (claude/sonnet/medium)

## 규칙

저장소 안에는 `CLAUDE.md`, `AGENTS.md`가 없다. 적용 규칙의 출처는 아래와 같다.

실행 환경
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: CPU에서만 실행하고, `TTA` 환경에 설치된 `numpy`, `scipy`만 쓰며 추가 설치는 하지 않는다.
- `research_runs/2026-12-01_spmv_speedup/env.txt`: Python 3.11.15, `numpy==2.4.6`, `scipy==1.17.1`, base commit `cfa16a4`. 목록에 `pytest`와 `numba`가 없다. venv를 직접 실행해 확인하지는 않았다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: 반복 최대 4회, crash 수리 2회, `bench_rounds: 3`, 실행 제한 3분이다. `timing_rule: "single"`의 정의는 저장소에 없다.

평가 계약과 금지 사항
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: guard는 순수 파이썬 float64 기준 출력 대비 `max_abs_err <= 1e-12`, NaN/Inf 없음, `tests/test_spmv.py` 통과다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: metric은 `diffuse` 실행 시간 중앙값(ms, 예시 n=20000, avg_degree=12, steps=10)이다. 낮을수록 좋고 최소 개선폭은 2.0%다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: `spmv`, `diffuse`의 시그니처와 `float64` `np.ndarray` 반환을 유지한다. 결과 캐싱, `float32` 강등, 스텝 조기 중단은 금지다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: `make_random_csr`의 동작과 시드 재현성을 유지한다.
- 이번 지시문(저장소 파일 아님): git은 log/show/diff/status만 쓴다. 새 출력은 `research_runs/2026-12-01_spmv_speedup/` 아래 지정 폴더에만 쓴다. 프로세스 종료, 자격 증명 읽기, 평가 정답 탐색은 금지다.

결과 기록 형식과 코드 스타일 (저장소 밖 `~/.claude/CLAUDE.md`)
- 벤치 스크립트는 위에서 아래로 읽히게 단독 실행형으로 쓴다. argparse 하위 명령, dataclass 설정, 클래스 계층은 쓰지 않는다. 시간은 `time.perf_counter()`로 잰다.
- 공용 측정·저장 코드는 번들당 `common.py` 하나에 둔다. 기존 결과 폴더는 덮어쓰지 않는다.
- 수치는 방금 생성한 결과 파일을 다시 읽고 경로와 키를 인용한다. 커밋 전에는 절대경로를 치환한다.
- 이 파일의 결과 경로 규칙(`results_on_<TAG>/`)은 이번 지시문의 `research_runs/` 제한과 겹친다. 이번 실행에서는 지시문의 제한을 따르는 것이 맞다고 본다.

## 재사용 자산

- `src/spmv.py:8` `spmv`: 이중 루프 CSR 곱이며 최적화 대상이자 기준(B0) 구현이다.
- `src/spmv.py:28` `diffuse`: 확산 반복이며 매 스텝 `nxt`를 새로 할당하고 원소별 루프로 갱신한다.
- `src/spmv.py:50` `make_random_csr`: 그대로 쓸 수 있는 유일한 입력 생성기다. 시드 고정, 행 합 1이며 `(indptr, indices, data, x0)`를 반환한다.
- `tests/test_spmv.py:12` `test_spmv_small_exact`: 3x3 정답 비교(허용 오차 1e-14)다.
- `tests/test_spmv.py:23` `test_diffuse_preserves_l1_norm`: 이름과 달리 L1 노름은 검사하지 않고 shape, 유한값, `max(abs) <= 1`만 본다.
- `tests/test_spmv.py:31`: `__main__` 블록이 있어 `python tests/test_spmv.py`로 pytest 없이 실행된다.
- `README.md`: 확산 식과 `1e-12` 정확도 목표를 적은 설명이다.
- `.gitignore`: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.autoresearch/`를 제외한다.
- `research_runs/2026-12-01_spmv_speedup/providers.yaml`: 단계별 모델 호출 설정이며 실험 코드는 아니다.

없는 것: 벤치마크 스크립트, 타이밍 함수, `max_abs_err` 지표 함수, 기준 출력 파일, `test_gate.py`(`00_spec.md`의 `pilot_check`가 언급)는 저장소에 없다.

구현할 때 주의할 점 (코드를 읽고 판단한 것이며 실행 확인은 안 했다)
- `src/spmv.py:58`: 열 인덱스를 복원 추출하므로 한 행에 중복되거나 정렬되지 않은 인덱스가 생길 수 있다. SciPy에서 `sum_duplicates()`나 `sort_indices()`를 부르면 합산 순서가 바뀌고, 복사 없이 만들었다면 호출자의 배열이 바뀔 수 있다.
- `src/spmv.py:23`: 기준 코드는 `data`, `x`를 float64로 바꾼 뒤 곱한다. 벡터화할 때도 곱하기 전에 변환해야 한다.
- `src/spmv.py:38`: `steps=0`이면 `x0`의 복사본을 반환한다. 이 동작은 유지해야 한다.
- `tests/test_spmv.py`: B0 출력과 비교하는 검사가 없어 guard의 오차 조건은 별도 검사가 필요하다.

## 관련 과거 결과

- 없음. `research_runs/2026-12-01_spmv_speedup/`에는 `00_spec.md`, `env.txt`, `providers.yaml`만 있고 결과 파일이나 노트는 검색되지 않았다.
- git 이력(`git log --all`)은 초기 커밋 `cfa16a4`(`README.md`, `src/spmv.py`, `tests/test_spmv.py`, `.gitignore`) 하나뿐이다.
- 계획서의 `source_repo`(`<repo>`)는 작업 공간 밖이라 조사하지 않았다.

파일은 고치지 않았다. 셸 명령 하나가 권한 거부로 실행되지 않았는데, 허용 목록 밖인 `git check-ignore`가 섞여 있었다. 필요한 파일은 Read와 Glob으로 읽었다.


# lit_search (agy/neon/medium)

## SoTA Baselines

1. SciPy CSR 희소 행렬-벡터 곱 (`scipy.sparse.csr_matrix` / `csr_array` 및 `_sparsetools.csr_matvec`)
- 종류: classical
- 출처: Virtanen et al., 2020, Nature Methods 17(3):261-272, arXiv:1907.10121, DOI: 10.1038/s41592-019-0686-2; C++ 커널 구현: https://github.com/scipy/scipy/blob/main/scipy/sparse/sparsetools/csr.h
- 재현에 필요한 핵심 설정: 입력 `(indptr, indices, data)`를 복사 없이(`copy=False`) `csr_matrix((data, indices, indptr), shape=(n, n))`로 구성하거나 내부 C++ 템플릿 커널 `scipy.sparse._sparsetools.csr_matvec`를 직접 호출해 `float64` 정확도를 유지한다. [spmv.py](file://<repo>/src/spmv.py)의 `diffuse`에서는 `steps` 루프 밖에서 행렬 래핑을 1회만 수행하고, `(1 - alpha) * x0`를 사전 계산하며, 매 스텝 벡터 갱신을 NumPy 벡터 연산 또는 in-place 갱신으로 처리해 파이썬 루프와 배열 재할당을 제거한다.

2. NumPy 벡터화 세그먼트 리덕션 (`np.add.reduceat` 기반 CSR SpMV)
- 종류: classical
- 출처: Harris et al., 2020, Nature 585:357-362, arXiv:2006.10256, DOI: 10.1038/s41586-020-2649-2
- 재현에 필요한 핵심 설정: `scipy.sparse`를 쓰지 않는 순수 NumPy 기준선이다. `products = data * x[indices]`를 계산한 뒤 `indptr[:-1]`을 구간 시작 인덱스로 넘겨 `np.add.reduceat(products, indptr[:-1])`로 행별 합을 구한다. 빈 행(`indptr[i] == indptr[i+1]`)이 있는 일반 CSR 입력에서는 `np.diff(indptr) > 0` 마스크로 비어 있지 않은 행만 선택해 결과 배열에 채워야 정확도 기준(`max_abs_err <= 1e-12`)을 만족한다.

3. Merge-based Parallel CSR SpMV
- 종류: classical
- 출처: Merrill & Garland, 2016, SC16 (International Conference for High Performance Computing, Networking, Storage and Analysis), DOI/arXiv: 미확인
- 재현에 필요한 핵심 설정: 별도 포맷 변환 없이 표준 CSR의 `indptr`와 비영원소 시퀀스에 2차원 Merge Path 분할을 적용해 멀티코어 CPU와 GPU에서 행 길이 편차에 따른 부하 불균형을 제거한다. 본 과제의 제약(외부 패키지 설치 금지, CPU NumPy/SciPy 한정)에서는 직접 구현 대상이 아니라 네이티브 병렬 CSR SpMV의 성능 상한 참조선으로 둔다.

4. CSR5 (교차 플랫폼 타일 기반 SpMV)
- 종류: classical
- 출처: Liu & Vinter, 2015, ICS '15, pp. 339-350, arXiv:1503.05032, DOI: 10.1145/2751205.2751209
- 재현에 필요한 핵심 설정: 표준 CSR을 2차원 타일(슬라이스)로 분할해 불규칙 희소 행렬에서도 SIMD 벡터화와 스레드 부하 균형을 확보하며, 포맷 변환 비용을 수 회의 SpMV 수준으로 낮춘다. 전용 C++/SIMD 코드가 필요하므로 본 환경에서는 학계 기준선 참조용으로 사용한다.

## Known Approaches

1. 감쇠 그래프 확산 및 Personalized PageRank 거듭제곱 반복(Power Iteration) 최적화
- 출처: Page, Brin, Motwani, Winograd, 1999 (Stanford Technical Report, DOI/arXiv: 미확인); Haveliwala, 2002, WWW 2002 (DOI/arXiv: 미확인).
- 내용: `x_{t+1} = (1 - alpha) x0 + alpha A x_t` 반복에서 상수항 `(1 - alpha) x0` 사전 계산, `alpha`를 행렬 `data`에 미리 곱한 스케일드 CSR 사용, 이중 버퍼(ping-pong buffer)와 in-place 벡터 갱신(`np.add`, `np.multiply`의 `out` 인자)으로 임시 배열 할당과 메모리 대역폭을 줄이는 통상적 기법이다.

2. SciPy 래퍼 오버헤드 우회 및 `csr_matvec` 누적 융합(Fused AXPY)
- 출처: SciPy 소스코드 (`_compressed.py`: https://github.com/scipy/scipy/blob/main/scipy/sparse/_compressed.py, `sparsetools/csr.h`: https://github.com/scipy/scipy/blob/main/scipy/sparse/sparsetools/csr.h).
- 내용: `csr_matrix` 생성 및 `@` 연산자의 반복적인 입력 검증/디스패치 비용을 피하기 위해 `_sparsetools.csr_matvec`를 직접 호출한다. 또한 `csr_matvec`가 `Yx[i] += sum` 형태로 출력 버퍼에 누적하는 특성을 이용해, 출력 버퍼를 `(1 - alpha) * x0`로 초기화한 뒤 스케일드 행렬(`alpha * data`)로 `csr_matvec`를 호출하면 별도의 `ax` 배열과 추가 벡터 덧셈 패스를 생략할 수 있다. 단, 덧셈 순서 변화가 `1e-12` 오차 한계 이내인지 확인이 필요하다.

3. CSR 인덱스 32비트 축소(`int64`에서 `int32`로 변환)
- 출처: SciPy `sparsetools` 인덱스 타입 디스패치(https://github.com/scipy/scipy/blob/main/scipy/sparse/_compressed.py), Williams et al., 2009, Parallel Computing (DOI/arXiv: 미확인).
- 내용: `n`과 `nnz`가 32비트 정수 범위 안에 있을 때 `indptr`와 `indices`를 `int32`로 다운캐스팅해 메모리 트래픽과 캐시 점유량을 줄이는 기법이다. `steps=10`처럼 반복 횟수가 작을 때는 변환 비용이 SpMV 절감량을 상회할 수 있으므로 실측 검증이 필요하다.

4. 행렬 내 열 인덱스 정렬 및 중복 엔트리 병합(Canonical CSR)
- 출처: Virtanen et al., 2020, arXiv:1907.10121 (`scipy.sparse.csr_matrix.sort_indices`, `sum_duplicates`).
- 내용: 각 행의 `indices`를 오름차순 정렬해 `x[col]` 간접 접근의 공간 지역성을 높이고, 중복 열을 합쳐 `nnz`를 줄이는 기법이다. `make_random_csr`처럼 중복 열이 생길 수 있는 무작위 행렬에 적용 가능하지만, 정렬 전처리 비용이 10회 반복 안에서 회수되는지 확인해야 한다.

5. 대역폭 축소 그래프 재정렬(Reverse Cuthill-McKee 등)
- 출처: Cuthill & McKee, 1969, Proceedings of the 24th National Conference of the ACM, pp. 157-172 (DOI/arXiv: 미확인); Williams et al., 2009, Parallel Computing (DOI/arXiv: 미확인).
- 내용: 노드 순서를 재배열해 비영원소를 대각선 부근에 모아 `x` 벡터 캐시 적중률을 높이는 기법이다. 균일 무작위 그래프에서는 대역폭 축소 효과가 제한적이며, 재정렬 비용이 소수 스텝(`steps=10`)의 실행 시간을 크게 초과하는 경우가 많다.

6. 레지스터/캐시 블로킹 및 블록 포맷 전환(BCSR, OSKI)
- 출처: Vuduc, Demmel, Yelick, 2005, Journal of Physics: Conference Series (SciDAC 2005, DOI/arXiv: 미확인); Williams et al., 2009, Parallel Computing (DOI/arXiv: 미확인).
- 내용: 희소 행렬을 작은 밀집 블록 단위(BCSR 등)로 묶어 인덱스 대역폭과 루프 오버헤드를 줄이는 기법이다. 블록 구조가 없는 무작위 그래프에서는 0 패딩 증가로 성능이 저하된다.

7. 통신 회피 Matrix Powers Kernel 및 행렬 제곱(`A^2`) 기반 스텝 축소
- 출처: Mohiyuddin, Hoemmen, Demmel, Yelick, 2009, SC09 (DOI/arXiv: 미확인).
- 내용: 여러 스텝의 SpMV를 단일 커널로 융합해 메모리 계층 이동을 줄이거나, `A^2`를 명시적으로 계산해 반복 횟수를 절반으로 줄이는 접근이다. 희소 행렬의 명시적 제곱(`A @ A`)은 fill-in으로 `nnz`가 평균 차수의 제곱 수준으로 늘어나므로 `avg_degree=12`, `steps=10` 설정에서는 연산량과 메모리가 오히려 증가한다.


같은 프로젝트의 지난 실행에서 버려진 것:
없음 (이 프로젝트의 첫 실행)

후보:
SciPy 희소 행렬 커널(`_sparsetools.csr_matvec`)의 내부 동작과 감쇠 확산 점화식의 대수적/메모리 구조를 결합한 3개 후보를 제안한다.

---

### D2_A

- **title**: 이산시간 상태공간 게이지 변환(Exponential Gauge Rescaling) 기반 무복사 융합 `csr_matvec` 확산
- **mechanism**:
  감쇠 확산 점화식 $x_{t+1} = (1 - \alpha) x_0 + \alpha A x_t$를 이산시간 선형 동역학계의 상태 변수 변환 $z_t = \alpha^{-t} x_t$로 재정식화한다. 그러면 점화식은
  $$z_0 = x_0, \qquad z_{t+1} = c_t x_0 + A z_t \quad \left(c_t = (1 - \alpha)\alpha^{-(t+1)}\right), \qquad x_S = \alpha^S z_S$$
  로 동치 변환된다. 구현은 다음과 같다.
  1. `data`에 `alpha`를 곱하는 $O(\text{nnz})$ 복사/배열 할당 없이 원본 `indptr, indices, data`를 그대로 `_sparsetools.csr_matvec`에 전달한다(이미 C-contiguous `float64`이면 zero-copy).
  2. 두 개의 길이 $n$ 버퍼(`z_curr`, `z_next`)를 번갈아 쓰며, 각 스텝 $t$에서 `np.multiply(x0_arr, c_t, out=z_next)`로 출력 버퍼를 초기화한 직후 `csr_matvec(n, n, indptr, indices, data, z_curr, z_next)`를 호출해 `z_next += A @ z_curr`를 제자리 누적한다.
  3. 루프 종료 후 `z_curr *= alpha**steps`를 1회 수행한다. $|\alpha|$가 매우 작거나 `steps`가 커서 $|\alpha|^{-S}$가 부동소수점 한계에 근접할 때(예: $S \cdot |\ln |\alpha|| > 50$)는 $K$스텝마다 `z_curr *= alpha**K`로 주기적 재정규화(chunked renormalization)를 적용하고, $\alpha = 0$이면 즉시 `x0_arr.copy()`를 반환한다.
- **Known Approaches와의 차이**:
  Known Approaches 1, 2는 `alpha * data`를 미리 계산해 행렬에 흡수한다. 그러나 `n=20000, avg_degree=12`에서 `alpha * data`는 1.92 MB 임시 배열을 할당하고 3.84 MB 메모리를 읽고 쓰므로, `steps=10` 전체 SpMV 트래픽의 약 10%에 해당하는 추가 비용을 만든다. D2_A는 스케일 인자 $\alpha$를 $O(\text{nnz})$ 행렬 연산에서 $O(1)$ 스칼라 계수 $c_t$와 $O(n)$ 벡터 연산으로 옮겨 $O(\text{nnz})$ 할당과 메모리 패스를 완전히 제거한다.
- **pilot_setup**:
  1. 정확도 검증: [spmv.py](file://<repo>/src/spmv.py) 기준 B0 대비 `n=64, avg_degree=8, steps=10, alpha=0.85`와 경계 조건(`steps=0`, `alpha=0.0`, `alpha=1.0`, `alpha=0.1, steps=50`)에서 `max_abs_err <= 1e-12` 및 호출자 입력 배열 불변 확인.
  2. 속도 파일럿: `n=20000, avg_degree=12, steps=10`, 3회 반복 중앙값(ms) 측정.
- **kill_if**:
  `n=20000, avg_degree=12, steps=10`에서 중앙값 실행 시간이 동일 `_sparsetools.csr_matvec` 기반 대조군(`alpha_data = alpha * data` + `np.copyto(y, (1-alpha)*x0)`) 대비 2% 이상 빠르지 않거나, 임의의 유효 $(\alpha, \text{steps})$에서 `max_abs_err > 1e-12`가 발생하면 버린다.
  핵심 반증 대조군: `alpha * data` 사전 스케일링과 `np.copyto`를 사용하는 Known Approach 2 구현.
- **실패 위험**:
  - 작은 $\alpha$와 큰 `steps`에서의 오버플로 위험: 주기적 재정규화($K$스텝 단위 스케일 리셋)로 회피한다.
  - 덧셈 순서 변화로 인한 수치 오차: $\alpha=0.85, S=10$에서 $\alpha^{-10} \approx 5.08$이므로 조건수 악화가 미미하며, 중복/미정렬 열 인덱스에 `sort_indices`/`sum_duplicates`를 호출하지 않으므로 행 내부 합산 순서가 B0와 동일하게 유지된다.
  - 비연속 또는 비-`float64` 입력 배열: fast-path 조건 검사 후 필요한 경우에만 `np.ascontiguousarray(..., dtype=np.float64)`로 변환한다.

---

### D2_B

- **title**: Zero-Copy `indptr` 뷰 슬라이싱과 NNZ-균형 이진 분할을 이용한 멀티스레드 `csr_matvec` 병렬 확산
- **mechanism**:
  SciPy C++ 커널 `csr_matvec`는 `for (i = 0; i < n_row; i++) for (jj = Ap[i]; jj < Ap[i+1]; jj++)` 구조로 동작하며 C++ 실행 중 Python GIL을 해제하고 `Ap[0]`이 0일 것을 요구하지 않는다. 이 구조적 성질을 이용해 행렬 복사 없이 멀티코어 병렬화를 구현한다.
  1. `diffuse` 시작 시 `targets = np.linspace(0, nnz, P + 1, dtype=np.int64)`에 대해 `cuts = np.searchsorted(indptr, targets)`를 1회 실행해 $O(P \log n)$ 시간으로 비영원소 수(NNZ)가 균등한 $P$개 행 구간 `[r_k, r_{k+1})`을 구한다.
  2. 각 워커 스레드 $k$는 zero-copy 뷰 `indptr[r_k : r_{k+1} + 1]`과 `y[r_k : r_{k+1}]`, 그리고 전체 공유 배열 `indices, data, x`를 받아 D2_A의 게이지 초기화(`y_k = c_t * x0_k`)와 `_sparsetools.csr_matvec`를 병렬 수행한다.
  3. 스텝당 `Future` 생성 비용을 없애기 위해 `threading.Barrier`로 동기화하는 경량 워커 스레드 또는 모듈 단위 재사용 스레드 풀을 두고, `nnz`가 임계값 미만인 작은 입력(예: `tests/test_spmv.py`의 `n=64`)은 단일 스레드 fast-path로 분기한다.
- **Known Approaches와의 차이**:
  기존 SciPy/NumPy 접근(Known Approaches 1~4)은 모두 단일 스레드로 동작하며, SoTA 3(Merge-based Parallel SpMV)은 별도 C++/OpenMP 구현을 전제로 한다. D2_B는 외부 패키지 없이 표준 라이브러리 스레드와 SciPy `csr_matvec`의 `Ap[0] != 0` 허용 및 GIL 해제 특성만으로 NNZ-균형 병렬 SpMV를 zero-copy로 달성한다.
- **pilot_setup**:
  1. 사전 검증: `n=64`에서 `indptr[r_k : r_{k+1} + 1]` 슬라이스를 `_sparsetools.csr_matvec`에 넘겼을 때 예외 없이 동작하고 B0 대비 `max_abs_err <= 1e-12`인지 확인.
  2. 속도 파일럿: `n=20000, avg_degree=12, steps=10`에서 스레드 수 $P \in \{2, 4\}$의 중앙값 실행 시간을 단일 스레드 `csr_matvec`와 비교(및 `n=100000`에서 스케일링 교차점 확인).
- **kill_if**:
  (1) SciPy 1.17.1의 `_sparsetools.csr_matvec`가 `Ap[0] > 0` 뷰를 거부하거나 GIL을 해제하지 않거나, (2) 평가 환경의 `timing_rule: "single"`이 단일 스레드 실행만을 허용하거나, (3) `n=20000, avg_degree=12, steps=10`에서 스레드 동기화 오버헤드 때문에 단일 스레드 D2_A 대조군보다 2% 이상 빠르지 않으면 버린다.
  핵심 반증 대조군: 동일 코드에서 $P=1$ 단일 스레드로 실행한 D2_A 구현.
- **실패 위험**:
  - `timing_rule: "single"` 제약 충돌 위험: `repo_scan`에서 정의가 미확인이므로 파일럿 단계에서 평가 규칙을 먼저 확인해야 한다.
  - 스레드 생성 및 스텝 경계 동기화 오버헤드: 10스텝 전체가 1~2 ms 수준이므로 매 호출 스레드 풀을 생성하면 역효과가 난다. 영속 워커 풀과 `Barrier`로 스텝당 동기화 비용을 최소화하고, 임계값 미만 `nnz`는 단일 스레드로 우회한다.
  - 수치 정확도 및 입력 불변성: 각 행은 서로 독립적으로 계산되며 행 내부 합산 순서가 원본 CSR과 완전히 같아 레이스 컨디션이나 부동소수점 순서 변화가 없다.

---

### D2_C

- **title**: 열-스트립 L1 캐시 블로킹(Vertical Strip CSR) + `int32` 국소 인덱스 압축과 `csr_matvec` 누적 융합
- **mechanism**:
  무작위 그래프 CSR SpMV에서 `x[col]`의 비연속 간접 접근이 L1/L2 캐시 미스를 유발하는 점에 착안해, 행렬 $A$를 열 방향 폭 $W = 2^b$(예: $W = 4096$, `float64` 기준 32 KB로 L1d 캐시 상주)의 $B = \lceil n / W \rceil$개 수직 스트립 $A = [A^{(0)}, \dots, A^{(B-1)}]$로 분할한다.
  1. `diffuse` 루프 진입 전 1회 전처리로 `strip_id = indices >> b`를 계산하고 각 스트립 $k$에 속한 엔트리를 모아 국소 열 인덱스 `indices_k = (indices[mask] - k * W).astype(np.int32)`와 `indptr_k`(int32), `data_k`를 구성한다.
  2. 각 스텝에서 출력 벡터 `y`를 `c_t * x0`로 초기화한 뒤, $k = 0, \dots, B-1$에 대해 `_sparsetools.csr_matvec(n, W_k, indptr_k, indices_k, data_k, x[k*W : (k+1)*W], y)`를 순차 호출한다. `csr_matvec`의 기본 누적(`y += ...`) 성질 덕분에 스트립별 임시 출력 버퍼 없이 단일 `y`에 합산된다.
  3. 각 스트립 실행 동안 접근하는 입력 벡터 슬라이스 `x[k*W : (k+1)*W]`가 L1d 캐시에 고정되고, 인덱스 배열 크기도 `int64`에서 `int32`로 절반 축소된다.
- **Known Approaches와의 차이**:
  Known Approach 3(`int32` 다운캐스팅)은 전체 행렬의 메모리 크기만 줄이고 `x` 접근 지역성은 개선하지 못하며, Known Approach 5(RCM)와 6(BCSR)은 무작위 그래프에서 대역폭 축소나 밀집 블록 형성이 불가능하다. D2_C는 그래프 위상이나 블록 구조에 의존하지 않고 열 도메인 분할만으로 `x`의 워킹 셋을 L1 캐시 크기로 강제 제한하면서, `csr_matvec`의 누적 의미를 활용해 추가 출력 버퍼 없이 결합한다.
- **pilot_setup**:
  `n=64, W=16`에서 B0 대비 `max_abs_err <= 1e-12`를 검증한 뒤, `n=20000, avg_degree=12, steps=10`(및 `steps=30`, `n=100000`)에서 (a) 스트립 분할 전처리 시간과 (b) 반복 루프 시간을 분리 측정해 단일 CSR `int32` `csr_matvec`와 비교한다.
- **kill_if**:
  `n=20000, avg_degree=12, steps=10`에서 (전처리 시간 + 10스텝 누적 `csr_matvec` 시간)의 중앙값이 단일 CSR `int32` + D2_A 대조군보다 2% 이상 빠르지 않거나, 스트립 분할에 따른 합산 순서 변화로 `max_abs_err > 1e-12`가 발생하면 버린다.
  핵심 반증 대조군: 열 분할 없이 `indptr, indices`만 `int32`로 변환한 단일 CSR `csr_matvec`(Known Approach 3 + D2_A).
- **실패 위험**:
  - 전처리 상각 실패 위험: `n=20000, steps=10`에서는 전체 반복 시간이 짧아 $O(\text{nnz})$ 스트립 분할 비용이 L1 캐시 적중 이득을 초과할 가능성이 높다. 파일럿에서 전처리 시간과 루프 시간을 분리 측정해 상각 불가능 시 즉시 기각한다.
  - 스트립 간 행 합산 순서 변화: 같은 행의 열 원소들이 스트립 순서로 재배치되어 부동소수점 덧셈 순서가 달라진다. `make_random_csr`처럼 비음수 행 확률 행렬에서는 소거 오차(catastrophic cancellation)가 없으나, 음수 가중치가 섞인 일반 행렬 테스트를 파일럿에 포함해 `max_abs_err <= 1e-12` 유지 여부를 검증한다.
  - 호출자 배열 불변성: 새 스트립 배열을 생성하므로 입력 `indptr, indices, data`는 수정되지 않는다.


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

## 사전 확인

`src/spmv.py`를 읽어 확인한 내용은 두 가지다. 기준 구현(B0)은 순수 파이썬 이중 루프이고, `make_random_csr`는 `int64` 인덱스와 합이 1로 정규화된 `x0`를 반환한다. 따라서 n=20000일 때 `x`의 각 값은 1e-4 이하이고, `x` 벡터 전체는 약 160 KB다.

SciPy 커널 동작(GIL 해제 여부, `Ap[0] != 0` 허용 여부)을 직접 실행해 확인하려 했으나 Bash 권한이 거부되어 하지 못했다. 아래에서 이 둘에 관한 판단은 추정이고, 파일럿에서 확인해야 한다.

공통 전제가 하나 있다. 어느 후보든 `csr_matvec`로 바꾸기만 하면 B0보다 수백 배 빨라진다. 그래서 세 후보는 모두 "SciPy 기반 기준선(Known Approach 1, 2) 위에 얹는 추가 이득"으로 심사했다.

## D2_A: 게이지 변환(상태 변수 z_t = α^(-t) x_t로 바꾸는 것) 융합 확산

- **개연성.** 핵심은 `alpha * data`의 O(nnz) 복사를 없애는 것이다. nnz는 약 24만이라 이 복사는 1회 약 0.1–0.2 ms로 추정된다. 10스텝 SpMV 전체 시간 대비 수 % 수준이므로 2% 기준 근처의 작은 이득이다. 측정 잡음에 묻힐 수 있지만 잴 수는 있다.
- **정확도.** `x` 값이 작아 절대오차 1e-12에는 여유가 크다. 덧셈 순서는 B0와 다르다. `csr_matvec`가 출력 버퍼에 있던 값부터 누적을 시작하는 것으로 알고 있는데, 그렇다면 `c_t*x0`가 행의 첫 항이 되기 때문이다(소스 미확인). 그래도 문제될 수준은 아니다.
- **약점.** 지수형 게이지와 주기적 재정규화는 불필요하게 복잡하다. 같은 효과를 더 단순하게 얻는 방법이 있다. 매 스텝 `y = ((1-α)/α)·x0`로 초기화하고 `csr_matvec`를 호출한 뒤 `y *= α`를 하면 된다. 이 방법은 오버플로 위험이 없고 α=0만 따로 처리하면 된다. 파일럿에 이 변형을 대조군으로 추가해야 한다. 게이지 방식이 그보다 빠를 근거는 없다.
- **kill_if.** 대조군(Known Approach 2)이 구체적이라 측정 가능하다.
- **판정: accept.** 가장 현실적인 첫 개선 경로다.

## D2_B: NNZ 균형 분할 멀티스레드 `csr_matvec`

- **개연성.** 행 구간마다 출력이 독립이라 정확도와 결정성은 보장된다. `indptr` 슬라이스를 넘겨도 `Ap[i]`가 전체 `indices`/`data` 배열의 절대 오프셋으로 쓰이므로 구조상 성립한다. 다만 n=20000에서는 한 스텝이 1 ms 안팎으로 추정되어, 파이썬 `Barrier`의 스텝당 동기화 비용(스레드당 수십 µs)이 이득을 상당 부분 깎을 수 있다.
- **불확실 요소.** `csr_matvec`의 GIL 해제 여부(미확인), 평가 박스의 코어 수, `timing_rule: "single"`의 정의(저장소에 없음)다. kill_if가 셋 모두를 명시하고 있어 파일럿 초반에 확인할 수 있다.
- **우려.** 모듈 수준의 영속 스레드 풀은 라이브러리 함수에 전역 상태를 남기고, 벤치 잡음을 키운다. 파일럿에서 반복 측정의 분산도 함께 보고해야 한다.
- **판정: accept.** 단일 스레드 기준선을 크게 넘을 수 있는 유일한 후보다. 단 D2_A(또는 위의 단순 변형)를 먼저 구현한 뒤에 시도한다.

## D2_C: 열 스트립 캐시 블로킹(열 방향으로 나눠 캐시에 올리는 기법)

- **개연성 낮음.** 160 KB인 `x`는 이미 L2 캐시에 들어간다. L1 블로킹으로 줄일 미스가 거의 없다.
- **비용이 이득보다 크다.**
  - 스트립 분할 전처리는 행 안에서 스트립별로 원소를 재배치해야 하는 O(nnz) 작업이다. numpy로는 수 ms가 들 것으로 보이며, 10스텝 전체 시간에 맞먹거나 넘는다.
  - 입력별 캐싱이 금지라 호출마다 이 비용을 다시 낸다.
  - 스트립마다 `indptr`와 `y`를 n 길이로 한 번씩 더 훑어야 해서 스텝당 메모리 트래픽도 늘어난다.
- 제안자 스스로도 전처리 비용을 상각하지 못할 가능성이 높다고 적었다.
- **판정: reject.**

```json
{"verdicts": [{"id": "D2_A", "verdict": "accept", "reason": "alpha*data 복사 제거로 얻는 이득은 작지만 잴 수 있고 정확도 위험도 낮다. 지수형 게이지 대신 매 스텝 y=((1-a)/a)x0 초기화, csr_matvec, y*=a로 하는 단순 변형을 파일럿 대조군에 추가해야 한다."}, {"id": "D2_B", "verdict": "accept", "reason": "행 분할이라 정확도와 결정성은 안전하고 큰 추가 이득 가능성이 있다. GIL 해제(미확인), timing_rule 정의, 스텝당 Barrier 비용은 파일럿 초반 kill_if로 확인하고 D2_A 뒤에 시도한다."}, {"id": "D2_C", "verdict": "reject", "reason": "n=20000에서 x(160KB)는 이미 L2 캐시에 들어가 블로킹 이득이 거의 없고, 호출마다 드는 O(nnz) 스트립 분할 비용과 스트립별 추가 패스가 10스텝 안에서 상각되지 않는다."}]}
```


