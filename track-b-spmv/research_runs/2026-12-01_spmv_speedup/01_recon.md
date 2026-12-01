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
