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
