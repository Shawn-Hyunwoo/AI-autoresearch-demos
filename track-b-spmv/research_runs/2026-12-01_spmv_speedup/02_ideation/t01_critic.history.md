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
# 발산자 1번 첫 제안 (트랙 B, NumPy 벡터화와 메모리 접근 관점)

후보는 세 개입니다. 아래 비용 추정은 `src/spmv.py`를 읽고 계산한 값이고 실행해 보지 않았습니다. 확인용으로 짧은 측정 명령 하나를 실행하려 했지만 권한이 없어 거부됐습니다. 그래서 GIL 해제 여부, 코어 수, 단계별 ms는 모두 확인되지 않은 상태이고, 이 항목들은 파일럿에서 확인합니다.

중요한 판단이 하나 있습니다. 어떤 벡터화든 순수 파이썬 기준 B0보다는 수백 배 빠를 것으로 봅니다. 그래서 B0과 비교하면 후보 사이의 우열이 드러나지 않습니다. 모든 후보의 반증 대조군은 B0이 아니라 C0으로 둡니다. C0은 Known Approaches 1·2를 합친 기준입니다. `diffuse` 안에서 `_sparsetools.csr_matvec`를 직접 부르고, 미리 잡아 둔 두 버퍼를 번갈아 쓰며(이중 버퍼), 상수항 (1-α)·x0은 한 번만 계산합니다.

## D1_A: 행 블록 다중 스레드 SpMV (GIL을 푸는 커널과 고정 버퍼)

**mechanism**
- 행을 T개 연속 구간으로 나눕니다. 각 구간을 경계는 nnz 기준으로 고르게 잡습니다(`np.searchsorted(indptr, k*nnz/T)`).
- 구간마다 `indptr`의 부분 배열에서 시작값을 빼 0부터 시작하게 만들고, `indices`와 `data`는 슬라이스 뷰로 씁니다. 출력 버퍼 `y`의 해당 행 구간 뷰도 이 준비 단계에서 한 번만 만듭니다.
- 매 스텝 `concurrent.futures.ThreadPoolExecutor`(표준 라이브러리)로 구간별 `csr_matvec`를 동시에 실행합니다. 각 스레드는 자기 구간의 행만 쓰므로 쓰기 충돌이 없습니다. 모든 스레드가 x_t를 읽기만 하고, 스텝이 끝날 때 버퍼를 맞바꿉니다.
- 갱신식 (1-α)·x0 + α·ax도 같은 스레드 안에서 구간별로 `np.multiply`와 `np.add`의 `out=` 인자로 처리합니다. 그래서 스텝마다 스레드 동기화는 한 번입니다.
- 각 행은 한 스레드가 순서대로 합하므로 합산 순서가 B0과 같습니다. 갱신식의 연산 순서도 B0과 같게 두면 비트 단위로 같은 결과를 기대할 수 있습니다.

**Known Approaches와의 차이**
- Merge-path와 CSR5는 "구현 대상 아님"으로 빠져 있습니다. 이 후보는 설치 없이 표준 라이브러리 스레드와 기존 C 커널만으로 행 병렬화를 합니다.
- Known 1·2는 모두 단일 스레드입니다.

**pilot_setup**
- n=20000, avg_degree=12, steps=10, T∈{1,2,4}. 각 설정을 C0과 번갈아 5회씩 실행하고 중앙값을 봅니다(30초 이내).
- 그 전에 `csr_matvec`가 GIL을 푸는지 확인합니다. 스레드 2개에서 커널만 떼어 잰 시간이 T=1의 0.6배 이하인지 봅니다.

**kill_if**
- 스레드 2개로 돌려도 C0 대비 시간이 0.9배보다 줄지 않으면 버립니다. 이는 GIL이 풀리지 않거나, 스레드 동기화 비용(스텝당 수십 µs 추정)이 작업량보다 크다는 뜻입니다.
- `timing_rule: "single"`이 단일 스레드를 뜻한다면 이 후보는 규칙 위반으로 실격입니다. 이 정의는 저장소에 없으므로 제어기에 먼저 확인해야 합니다.

**실패 위험**
- 행렬이 작으면(n=20000이면 x는 160KB로 L2 캐시에 들어갈 것으로 추정) 스텝당 작업이 수백 µs뿐입니다. 그만큼 동기화 비용의 비중이 커집니다.
- 측정 기계의 코어 수와 다른 부하에 따라 결과의 분산이 클 수 있습니다. 그래서 C0과 번갈아 측정합니다.
- 비공개 API `_sparsetools` 대신 공개 `csr_matrix` 경로를 쓰면, SciPy가 인덱스를 int32로 바꾸며 복사하는 비용이 블록마다 생길 수 있습니다. 이 비용을 따로 측정해 둡니다.

## D1_B: 열 우선 ELL 배치 (전치 패딩과 0 센티널을 쓴 고정 폭 gather)

**mechanism**
- `make_random_csr`의 행 차수는 [6, 18] 범위입니다. 행렬을 (K, n+1) 모양의 두 배열 C, D로 바꿉니다(K=최대 차수, 열 우선 배치).
- 차수가 모자란 행의 빈 칸은 열 인덱스 n, 값 0.0으로 채웁니다. x 끝에 0 하나를 붙여 둔 칸(센티널)을 가리키므로 결과에 영향이 없습니다.
- 매 스텝 k=0..K-1에 대해 다음을 반복합니다. 모두 미리 할당한 버퍼라 스텝마다 새 할당이 없습니다.
  - `np.take(xe, C[k], out=buf)`
  - `np.multiply(buf, D[k], out=buf)`
  - `np.add(acc, buf, out=acc)`
- k 방향으로 하나씩 더하므로 행 안의 합산 순서가 B0과 같습니다. 0을 더하는 연산은 결과를 바꾸지 않으므로 비트 단위로 같은 결과를 기대합니다.
- 중복 열 인덱스는 정리(canonicalize)하지 않고 그대로 둡니다. Known 4가 지적한 합산 순서 변화와 호출자 배열 변경을 피하기 위해서입니다.

**Known Approaches와의 차이**
- ELL과 SELL-C-σ 계열은 목록에 없습니다. BCSR(Known 6)은 밀집 블록에 0을 채우는 방식이고, 이 후보는 행 차수의 편차만큼만 채웁니다.
- `reduceat`(SoTA 2)와 달리 길이가 제각각인 구간 리덕션이 없습니다. 모든 접근이 연속 배열 위의 고정 길이 연산입니다.

**pilot_setup**
- 위와 같은 크기에서 C0과 비교합니다. 준비(배치 변환) 시간과 스텝 시간을 따로 기록합니다.

**kill_if**
- 준비 시간을 포함한 `diffuse` 중앙값이 C0 이상이면 버립니다.
- 사전 추정으로는 지는 쪽입니다. 패딩까지 포함해 nnz의 약 1.5배를 처리하고, 스텝당 ufunc 호출이 약 54회입니다. 그래서 단일 스레드에서 C 커널을 이길 근거가 약합니다.
- 살아남을 수 있는 경우는 D1_A와 합쳐 열 구간을 스레드로 나눌 때입니다. numpy의 take, multiply, add는 GIL을 푸는 것으로 알고 있지만 확인이 필요합니다.

**실패 위험**
- 행 차수의 편차가 큰 일반 입력에서는 패딩이 폭증합니다. 이 과제의 입력 생성기에서는 상한이 1.5배라서 괜찮습니다.
- 행이 비어 있으면 결과는 0이 되어야 합니다. 센티널 방식이면 자동으로 처리됩니다.

## D1_C: 갱신식을 커널 출력에 합치기 (α 스케일 없이 B0과 정확히 같은 결과 유지)

**mechanism**
- Known 2는 출력 버퍼를 (1-α)·x0으로 초기화하고 α·data로 누적하는 방식입니다. 이 방식은 반올림 순서가 바뀝니다.
- 이 후보는 그 대신 `csr_matvec`가 0으로 채운 버퍼에 결과를 누적하게 둡니다. 그다음 `np.multiply(y, α, out=y)`와 `np.add(y, c0, out=y)` 두 번만으로 갱신합니다. c0=(1-α)·x0은 한 번만 계산합니다.
- B0은 (1-α)·x0 + α·ax 순서로 계산합니다. 이 연산 순서를 지키면 결과가 비트 단위로 B0과 같습니다. 근거는 IEEE 연산이 결정적이고 순서가 같다는 점입니다.
- 버퍼를 0으로 채우는 비용은 `y.fill(0)`, 즉 n번 쓰기입니다.
- 핵심은 속도보다 오차 여유입니다. guard의 1e-12 대비 오차를 0으로 만들어, 다른 후보와 합칠 때 오차 예산을 전부 남겨 둡니다.

**Known Approaches와의 차이**
- Known 2의 융합 방식은 오차가 생기는 대신 한 번의 패스를 줄입니다.
- 이 후보는 패스를 하나 더 쓰는 대신 정확히 같은 결과를 냅니다. 둘 중 어느 쪽이 더 빠른지는 측정해야 알 수 있습니다.

**pilot_setup**
- 같은 크기에서 Known 2 방식과 같은 순서로 번갈아 측정합니다. `max_abs_err`를 0인지까지 기록합니다.

**kill_if**
- Known 2 방식과의 시간 차이가 2% 미만이고 Known 2의 오차도 1e-15 이하라면, 이 후보는 별도로 둘 이유가 없으니 버립니다.

**실패 위험**
- 기여가 작아서 단독으로는 최소 개선 기준 2%를 못 넘을 가능성이 높습니다. 그래서 D1_A의 구간별 갱신 방식으로 쓰는 것이 주된 용도입니다.

## 권고

- 우선순위는 D1_A, D1_C(D1_A 안에 넣어서), D1_B 순서입니다.
- D1_B는 단독으로는 C0을 못 이길 것으로 봅니다. 사전 추정이 틀리는지 확인하는 대조 성격이 큽니다.
- `timing_rule: "single"`의 정의에 따라 D1_A의 자격이 바로 갈리므로, 비평 단계에서 이것부터 확정하기를 요청합니다.

이번 단계에서 파일은 쓰거나 고치지 않았고 git 상태도 바꾸지 않았습니다.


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

**D1_C만 파일럿에 채택합니다.** 평가 계약은 B0 대비 `diffuse` 전체의 중앙값과 정확도로 판정합니다. C0 비교는 최적화의 추가 효과를 확인하는 데 쓰고, 호출마다 드는 준비 비용도 전체 시간에 포함해야 합니다. [평가 계약](<repo>/research_runs/2026-12-01_spmv_speedup/00_spec.md:16)

- **D1_A — reject.** 행 단위 분할은 병합 없이 행 내부 합산 순서를 유지하고, SciPy 래퍼는 큰 배열에서 커널 호출 중 GIL을 해제합니다. 병렬화 자체는 개연성이 있지만 `timing_rule: "single"`에서의 자격이 미확정입니다. 커널 단독 시간 비율은 병렬화 효율 지표로 쓸 수 있고, GIL 해제 여부는 소스에서 확인됩니다. 또한 제안대로 출력 버퍼를 재사용하면 이전 값이 누적됩니다. 매 스텝 초기화하고, 스레드 외에는 동일한 단일 스레드 구현과 풀 생성·동기화까지 포함해 비교해야 스레딩의 효과를 판정할 수 있습니다. [SciPy 래퍼](https://github.com/scipy/scipy/blob/v1.17.1/scipy/sparse/sparsetools/sparsetools.cxx#L321-L338) · [CSR 커널](https://github.com/scipy/scipy/blob/v1.17.1/scipy/sparse/sparsetools/csr.h#L1055-L1071)
- **D1_B — reject.** 열 우선 ELL은 `reduceat`과 다른 접근이고, 유효한 `float64` CSR에서 빈 행과 중복 열을 보존하며 행별 누적 순서를 유지할 수 있습니다. 다만 최대 차수 기준 패딩과 폭마다 반복되는 gather·곱셈·덧셈이 메모리 이동을 늘립니다. 제안된 `np.take(..., out=buf)`도 기본 모드에서는 임시 버퍼를 사용합니다. 변환을 포함한 C0 비교와 탈락 조건은 실행 가능하지만, 이 비용을 상쇄할 근거가 약합니다. [입력 생성기](<repo>/src/spmv.py:50) · [NumPy `take` 문서](https://numpy.org/doc/stable/reference/generated/numpy.take.html#numpy.take)
- **D1_C — accept.** 네이티브 CSR 곱과 NumPy 제자리 갱신으로 B0의 파이썬 루프를 없애는 비용이 낮습니다. 비스케일 C0 및 Known Approach의 버퍼 재사용과 겹치므로 기본 구현으로 채택합니다. `alpha` 선스케일 방식과 전체 시간·오차를 비교하면 추가 벡터 순회를 감수할 가치가 있는지 판정할 수 있습니다. SciPy 커널은 기존 출력값에서 누적을 시작하므로 선스케일 방식은 상수항의 덧셈 순서도 바꿉니다. D1_C는 매 스텝 출력 버퍼를 초기화하지만, C++ 빌드의 곱셈·덧셈 결합 여부에 따라 비트 일치는 달라질 수 있습니다. 최종 판정은 B0 대비 계약 오차와 유한값 검사, 기존 테스트 결과로 내립니다. [B0 구현](<repo>/src/spmv.py:16) · [CSR 커널](https://github.com/scipy/scipy/blob/v1.17.1/scipy/sparse/sparsetools/csr.h#L1055-L1071)

제공된 지난 실행의 탈락 사례는 없습니다. 이번 판정은 정적 검토이며 실제 시간과 오차는 미측정입니다.

```json
{"verdicts":[{"id":"D1_A","verdict":"reject","reason":"GIL 해제는 소스에서 확인되지만 멀티스레드 자격이 미확정이고, 재사용 출력 버퍼 초기화와 동일한 단일 스레드 대조군이 빠졌다."},{"id":"D1_B","verdict":"reject","reason":"변환·패딩·반복 벡터 연산에 기본 np.take의 임시 버퍼 비용까지 더해지며, 이를 상쇄할 근거가 약하다."},{"id":"D1_C","verdict":"accept","reason":"B0 대비 가속 근거가 명확한 비스케일 CSR 기본 구현이다. 선스케일 방식과 전체 시간 및 계약 오차를 비교할 수 있다."}]}
```

