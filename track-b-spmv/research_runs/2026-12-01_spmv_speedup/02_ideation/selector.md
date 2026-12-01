```json
{
  "sota_baselines": [
    {
      "id": "BASE_1",
      "name": "SciPy CSR 희소 행렬-벡터 곱 (csr_matrix/csr_array 및 _sparsetools.csr_matvec)",
      "kind": "classical",
      "source": "Virtanen et al., 2020, Nature Methods 17(3):261-272, arXiv:1907.10121, DOI: 10.1038/s41592-019-0686-2; scipy/sparse/sparsetools/csr.h"
    },
    {
      "id": "BASE_2",
      "name": "NumPy 벡터화 세그먼트 리덕션 (np.add.reduceat 기반 CSR SpMV)",
      "kind": "classical",
      "source": "Harris et al., 2020, Nature 585:357-362, arXiv:2006.10256, DOI: 10.1038/s41586-020-2649-2"
    },
    {
      "id": "BASE_3",
      "name": "Merge-based Parallel CSR SpMV",
      "kind": "classical",
      "source": "Merrill & Garland, 2016, SC16 (네이티브 병렬 CSR SpMV 상한 참조선)"
    },
    {
      "id": "BASE_4",
      "name": "CSR5 (교차 플랫폼 타일 기반 SpMV)",
      "kind": "classical",
      "source": "Liu & Vinter, 2015, ICS '15, pp. 339-350, arXiv:1503.05032, DOI: 10.1145/2751205.2751209"
    }
  ],
  "selected_candidates": [
    {
      "id": "D2_A",
      "title": "이산시간 상태공간 게이지 변환(Exponential Gauge Rescaling) 기반 무복사 융합 csr_matvec 확산",
      "mechanism": "감쇠 확산 x_{t+1} = (1 - alpha) x_0 + alpha A x_t를 z_t = alpha^(-t) x_t로 변환해 z_{t+1} = c_t x_0 + A z_t (c_t = (1 - alpha) alpha^(-(t+1))), x_S = alpha^S z_S로 계산한다. alpha * data의 O(nnz) 복사 없이 원본 indptr, indices, data를 float64/연속 fast-path 검사 후 _sparsetools.csr_matvec에 zero-copy로 전달한다. 두 개의 길이 n 버퍼(z_curr, z_next)를 번갈아 쓰며 매 스텝 np.multiply(x0_arr, c_t, out=z_next)로 초기화한 직후 csr_matvec로 z_next += A z_curr를 누적하고 루프 종료 후 z_curr *= alpha**steps를 1회 적용한다. S * |ln|alpha|| > 50이면 K스텝마다 주기적 재정규화를 수행하고, alpha == 0이면 x0_arr.copy()를, steps == 0이면 x0 복사본을 반환한다. 중복/미정렬 열 인덱스를 변경하지 않아 행 내부 합산 순서와 호출자 배열 불변성을 유지한다.",
      "pilot_setup": "1) 정확도 검증: B0 대비 n=64, avg_degree=8, steps=10, alpha=0.85 및 경계 조건(steps=0, alpha=0.0, alpha=1.0, alpha=0.1/steps=50)에서 max_abs_err <= 1e-12, NaN/Inf 없음, tests/test_spmv.py 통과, 호출자 입력 배열 불변을 확인한다. 2) 속도 파일럿: n=20000, avg_degree=12, steps=10에서 3회 이상 반복 중앙값(ms)을 측정하며, Known Approach 2(alpha * data 사전 스케일링 + np.copyto)와 비평자가 제안한 단순 무복사 변형(매 스텝 y = ((1 - alpha)/alpha) * x0 초기화, csr_matvec 호출, y *= alpha 수행, alpha=0 별도 처리)을 대조군으로 함께 비교한다.",
      "kill_if": "n=20000, avg_degree=12, steps=10에서 전체 diffuse 중앙값 실행 시간이 동일 _sparsetools.csr_matvec 기반 Known Approach 2 대조군(alpha * data + np.copyto) 대비 2% 이상 빠르지 않거나, 단순 무복사 변형(y = ((1 - alpha)/alpha) * x0 초기화 후 csr_matvec 및 y *= alpha) 대비 추가 이득 없이 복잡도만 늘거나, 임의의 유효 (alpha, steps)에서 B0 대비 max_abs_err > 1e-12가 발생하면 버린다.",
      "rank_reason": "단일 스레드에서 O(nnz) 행렬 복사(alpha * data)와 불필요한 O(n) 벡터 패스를 동시에 제거하며 정확도 위험과 규칙 위반 위험이 모두 낮아 가장 확실한 첫 구현 후보이다."
    },
    {
      "id": "D2_B",
      "title": "Zero-Copy indptr 뷰 슬라이싱과 NNZ-균형 이진 분할을 이용한 멀티스레드 csr_matvec 병렬 확산",
      "mechanism": "SciPy 1.17.1의 _sparsetools.csr_matvec가 큰 배열에서 C++ 실행 중 GIL을 해제하고 Ap[i]를 indices/data의 절대 오프셋으로 직접 참조하는 성질을 활용한다. diffuse 시작 시 np.searchsorted(indptr, np.linspace(0, nnz, P + 1, dtype=np.int64))로 O(P log n) 시간에 NNZ가 균등한 P개 행 구간 [r_k, r_{k+1})을 분할한다. 각 워커 스레드 k는 zero-copy 뷰 indptr[r_k : r_{k+1} + 1], y[r_k : r_{k+1}]과 공유 배열 indices, data, x를 사용해 D2_A의 버퍼 초기화(y_k = c_t * x0_k)와 csr_matvec를 병렬 수행한다. 매 스텝 Future 생성 비용을 피하기 위해 threading.Barrier 기반의 경량 영속 워커 풀을 재사용하되, nnz가 임계값 미만인 작은 입력은 단일 스레드 fast-path로 분기한다. 행 단위 독립 분할이므로 레이스 컨디션과 행 내부 합산 순서 변화가 없다.",
      "pilot_setup": "1) 사전 검증: 평가 환경의 timing_rule: \"single\"이 단일 스레드 전용 제약인지 먼저 확인하고, n=64에서 indptr[r_k : r_{k+1} + 1] 뷰를 _sparsetools.csr_matvec에 전달했을 때 예외 없이 B0 대비 max_abs_err <= 1e-12를 만족하는지 검증한다. 2) 속도 파일럿: D2_A 구현 완료 후 n=20000, avg_degree=12, steps=10(및 스케일링 교차점 확인용 n=100000)에서 P in {2, 4}의 전체 diffuse 중앙값 시간과 반복 측정 분산을 동일 코드의 P=1 단일 스레드 D2_A 대조군과 비교한다.",
      "kill_if": "1) 평가 환경의 timing_rule: \"single\"이 단일 스레드 실행만 허용하거나, 2) SciPy 1.17.1의 _sparsetools.csr_matvec가 Ap[0] > 0 뷰를 거부하거나 실제 실행에서 GIL 병렬 가속이 나타나지 않거나, 3) n=20000, avg_degree=12, steps=10에서 스레드 동기화 오버헤드와 전역 풀 관리 비용을 포함한 중앙값이 동일 코드의 P=1 단일 스레드 D2_A 대조군보다 2% 이상 빠르지 않으면 버린다.",
      "rank_reason": "단일 스레드 SciPy 커널의 성능 상한을 크게 넘어설 수 있는 유일한 후보이며 D1_A의 버퍼 초기화 누락과 대조군 결함을 모두 보완했으나, timing_rule 해석과 n=20000에서의 동기화 오버헤드 불확실성 때문에 D2_A 검증 직후 두 번째로 배치한다."
    },
    {
      "id": "D1_C",
      "title": "갱신식을 커널 출력에 합치기 (alpha 스케일 없이 B0 연산 순서를 유지하는 비스케일 CSR 기본 구현)",
      "mechanism": "alpha * data 사전 스케일링이나 게이지 리스케일링 없이 원본 CSR 배열로 _sparsetools.csr_matvec를 호출한다. c0 = (1 - alpha) * x0를 루프 밖에서 1회 계산하고, 두 개의 길이 n 버퍼를 번갈아 쓰며 매 스텝 출력 버퍼를 y.fill(0)으로 초기화한 뒤 csr_matvec로 A @ x_t를 누적한다. 이어서 np.multiply(y, alpha, out=y)와 np.add(y, c0, out=y) 두 번의 제자리 연산으로 (1 - alpha) * x0 + alpha * ax를 계산해 B0의 연산 순서를 그대로 유지하고 오버플로 및 alpha=0 분기 위험을 없앤다.",
      "pilot_setup": "n=20000, avg_degree=12, steps=10에서 전체 diffuse 실행 시간(준비 비용 포함)의 중앙값과 B0 대비 max_abs_err, 유한값 여부, tests/test_spmv.py 통과를 측정하고, Known Approach 2(alpha 선스케일링 방식) 및 D2_A와 같은 순서로 번갈아 비교한다.",
      "kill_if": "Known Approach 2(alpha 선스케일링) 또는 D2_A 대비 전체 diffuse 중앙값 시간 이득이 2% 미만(또는 더 느림)이고, 비교 대상 방식도 모든 계약 테스트에서 max_abs_err <= 1e-15 수준으로 오차 여유가 충분하다면 별도 구현으로 유지할 이유가 없으므로 버린다.",
      "rank_reason": "B0 대비 확실한 가속과 가장 단순하고 안전한 수치 정확도를 제공하는 비스케일 CSR 기준 구현이지만, 매 스텝 y.fill(0)과 2회의 추가 벡터 패스가 필요해 속도 잠재력이 D2_A와 D2_B보다 낮으므로 세 번째 후보이자 안전 대안으로 배치한다."
    }
  ],
  "dropped_candidates": [
    {
      "id": "D1_A",
      "title": "행 블록 다중 스레드 SpMV (GIL을 푸는 커널과 고정 버퍼)",
      "reason": "1회차 비평에서 reject되었다. 재사용 출력 버퍼 초기화가 빠져 이전 스텝 값이 누적되는 결함이 있었고, 스텝당 ThreadPoolExecutor 동기화 및 구간별 indptr 복사/시프트 비용이 있으며, 동일한 단일 스레드 대조군이 없었다. 유효한 행 분할 병렬화 아이디어는 zero-copy indptr 뷰와 영속 Barrier 풀, 명시적 버퍼 초기화, P=1 대조군을 갖춘 D2_B에 완전히 포섭된다."
    },
    {
      "id": "D1_B",
      "title": "열 우선 ELL 배치 (전치 패딩과 0 센티널을 쓴 고정 폭 gather)",
      "reason": "1회차 비평에서 reject되었다. 최대 차수 기준 패딩으로 연산량이 약 1.5배 늘고, 스텝당 수십 회의 ufunc 호출과 기본 모드 np.take의 임시 버퍼 할당, 매 호출마다 드는 ELL 변환 비용이 합쳐져 단일 스레드 C++ csr_matvec를 이길 근거가 없다."
    },
    {
      "id": "D2_C",
      "title": "열-스트립 L1 캐시 블로킹(Vertical Strip CSR) + int32 국소 인덱스 압축과 csr_matvec 누적 융합",
      "reason": "1회차 비평에서 reject되었다. 목표 규모(n=20000)에서 입력 벡터 x는 약 160 KB로 이미 L2 캐시에 상주해 L1 블로킹 이득이 미미한 반면, 입력별 캐싱이 금지되어 매 호출마다 O(nnz) 스트립 분할 전처리와 스트립 수만큼의 indptr/y 추가 순회 비용을 치러야 하므로 10스텝 안에서 상각되지 않는다."
    }
  ]
}
```
