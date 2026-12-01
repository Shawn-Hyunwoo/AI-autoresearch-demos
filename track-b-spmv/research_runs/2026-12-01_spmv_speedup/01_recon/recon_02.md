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
