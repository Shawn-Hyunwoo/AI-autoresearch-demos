### 1. 계획서 정리의 기지 여부 요약

- **1차 모멘트(trace) 기반 상계는 이미 고전적으로 증명됨**: 구간 $[m, M]$ 위의 볼록 함수 $-\log x$에 Lah-Ribarič (1973) 역 Jensen 부등식을 적용하면, 고정된 정규화 대각합 $\mu = \frac{1}{n}\operatorname{tr}(A)$ 하에서 $G(A) = \log\mu - \frac{1}{n}\log\det(A)$의 정확한 상계와 등호 조건(모든 고유값이 $\{m, M\}$에만 존재)이 즉시 도출된다. 이는 모든 확률측도 공간에서 더 이상 개선 불가능한 최적 상계이다.
- **2차 모멘트(trace 및 분산/Frobenius 노름) 기반 상계도 여러 형태로 이미 증명됨**: 행렬 분야에서는 Bai와 Golub (1997)이 고유값 구간과 $\operatorname{tr}(A), \operatorname{tr}(A^2)$ 및 Gauss-Radau 구적법을 이용해 $\log\det(A)$의 엄밀한 하계(즉 $G(A)$의 상계)를 제시했고, 확률 및 통계 분야에서는 Liao와 Berg (2019), Gao 등 (2020), Mazur 등 (2025), Mishra (2026)가 분산과 도함수/보조함수 기반의 Jensen gap 상하계를 제시했다.
- **시사점**: 계획서 2절의 방침대로 단순 1차 모멘트 상계에 머물면 기존 정리의 재서술에 그친다. 분산 $v$를 포함한 2차 모멘트 정확 상계(예: Gauss-Radau 형 극값 분포 상계와 Liao-Berg 형 상계의 통합 비교), 유한 차원 $n$의 정수 중복도(discrete integrality) 효과, 또는 스펙트럼 대칭성 등 추가 구조 제약 하의 정교화로 방향을 잡아야 신규성이 확보된다.

*(참고: 본 환경에서 외부 URL 직접 열람 명령인 `curl`이 권한 정책으로 차단되어 원문 PDF/HTML을 직접 열지 못했고, 모든 항목은 웹 검색 요약 결과에만 근거하므로 확인 상태를 `미확인`으로 표기한다.)*

---

### 2. 알려진 정리와 경계 (고전 문헌 및 최근 연구)

1. **Specht 비율 (trace 무관 역 AM-GM 상계)**
   - 내용: 구간 $[m, M]$의 양수들에 대해 산술평균과 기하평균의 비율 상한을 조건수 $h = M/m$만의 함수인 Specht 비율 $S(h) = \frac{h^{1/(h-1)}}{e \log(h^{1/(h-1)})}$로 제시한다. 로그를 취하면 $G(A) \le \log S(M/m)$의 trace 무관 기준선 상계가 된다.
   - 출처: W. Specht (1960), *Zur Theorie der elementaren Mittel*, Mathematische Zeitschrift 74, 91-98.
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

2. **Tchebycheff 시스템과 Markov-Krein 극값 분포 이론**
   - 내용: 유계 구간 $[m, M]$ 위에서 처음 몇 개 모멘트(예: 평균 $\mu$와 분산 $v$)가 고정된 확률측도 가운데 $\int_m^M g(x)\,d\mathbb{P}(x)$의 정확한 최대/최소를 달성하는 극값 분포가 소수 지지점을 갖는 이산 분포(정준 표현)임을 규명한다. $g(x)=\log x$에 적용하면 1차 및 2차 모멘트 제약 하의 이론적 최적 상계를 결정한다.
   - 출처: S. Karlin, W. J. Studden (1966), *Tchebycheff Systems: With Applications in Analysis and Statistics*, Interscience Publishers.
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

3. **Lah-Ribarič 역 Jensen 부등식 (1차 모멘트 기반 상계)**
   - 내용: 유계 구간 $[m, M]$ 위 볼록 함수에 대해 함숫값의 평균을 구간 양 끝점 $m, M$에서의 선형 보간으로 상계하는 역 Jensen 부등식을 증명한다. $f(x) = -\log x$에 적용하면 계획서의 trace 의존 1차 모멘트 상계와 일치한다.
   - 출처: P. Lah, M. Ribarič (1973), *Converse of Jensen's inequality for convex functions*, Univ. Beograd. Publ. Elektrotehn. Fak. Ser. Mat. Fiz. 412-460, 201-205.
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

4. **Cartwright-Field 분산 기반 AM-GM 정교화**
   - 내용: 양수 수열의 산술평균과 기하평균의 차이 $AM - GM$에 대해 분산으로 표현되는 명시적 상계와 하계를 제시한다. 로그 비율이 아닌 차이 형태이지만, 분산 기반 역 AM-GM 계열의 고전적 출발점이다.
   - 출처: D. I. Cartwright, M. J. Field (1978), *A refinement of the arithmetic mean-geometric mean inequality*, Proc. Amer. Math. Soc. 71(1), 36-38.
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

5. **Bai-Golub 행렬 모멘트 및 Gauss-Radau 구적법 기반 $\log\det(A)$ 경계**
   - 내용: SPD 행렬의 $\log\det(A) = \operatorname{tr}(\log A)$를 Riemann-Stieltjes 적분으로 표현하고, 고유값 구간 $[m, M]$과 저차 모멘트 $\mu_0 = n, \mu_1 = \operatorname{tr}(A), \mu_2 = \operatorname{tr}(A^2) = \|A\|_F^2$를 이용해 Gauss 및 끝점 고정 Gauss-Radau 구적법으로 엄밀한 상하계를 도출한다.
   - 출처: Z. Bai, G. H. Golub (1997), *Bounds for the trace of the inverse and the determinant of symmetric positive definite matrices*, Annals of Numerical Mathematics 4, 29-38 (일부 문헌에서 1996으로 인용). 관련 후속 종합서로 G. H. Golub, G. Meurant (1994, 2010), *Matrices, Moments and Quadrature*.
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

6. **Liao-Berg 분산 기반 Sharpened Jensen 부등식**
   - 내용: 2회 미분가능한 볼록 함수 $\phi$에 대해 Jensen gap $\mathbb{E}[\phi(X)] - \phi(\mathbb{E}[X])$을 분산 $\operatorname{Var}(X)$와 보조함수(또는 2차 도함수의 하한/상한)의 곱으로 상하계한다. $\phi(x) = -\log x$에 적용하면 구간 $[m, M]$에서 평균 $\mu$와 분산 $v$에 의존하는 닫힌형 상계를 제공한다.
   - 출처: J. G. Liao, A. Berg (2019), *Sharpening Jensen's Inequality*, The American Statistician 73(3), 278-281, arXiv:1707.08644 (https://arxiv.org/abs/1707.08644).
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

7. **평균 집중 분포에 대한 일반 Jensen gap 상하계**
   - 내용: 함수의 성장 특성과 분산 등 특정 모멘트를 활용해 Jensen gap의 일반적 상계와 하계를 도출하며, 평균 주위에 집중된 분포에서 타이트한 거동을 보인다.
   - 출처: X. Gao, M. Sitharam, A. E. Roitberg (2020 개정), *Bounds on the Jensen Gap, and Implications for Mean-Concentrated Distributions*, arXiv:1712.05267 (https://arxiv.org/abs/1712.05267).
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

8. **변분 추론 및 로그 함수를 위한 최근 Jensen gap 상하계 (2025)**
   - 내용: 로그 및 지수 함수에 중점을 두고 2차 분산 보정과 고차 일반화를 결합한 타이트한 Jensen gap 상하계를 도출한다.
   - 출처: M. Mazur, T. Dziarmaga, P. Kościelniak, Ł. Struski (2025), *Tight Bounds for Jensen's Gap with Applications to Variational Inference*, arXiv:2502.03988 (https://arxiv.org/abs/2502.03988).
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

9. **유계 Hessian 및 고차 모멘트 결합 Jensen 부등식 정교화 (2026)**
   - 내용: 2회 미분가능 볼록 함수에 대해 적분 나머지 Taylor 전개와 Grüss 형 부등식을 결합해 분산 외에 왜도, 첨도까지 반영하는 정교한 Jensen gap 경계를 제시한다.
   - 출처: S. Mishra (2026), *Refinements of Jensen's Inequality for Twice-Differentiable Convex Functions with Bounded Hessian*, arXiv:2601.05030 (https://arxiv.org/abs/2601.05030).
   - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

10. **행렬식 전개 기반 상대 오차 경계**
    - 내용: $\det(X) = \exp(\operatorname{tr}(\log X))$ 전개를 이용해 행렬식 및 로그 행렬식의 근사 수열과 상대 오차 경계를 도출한다.
    - 출처: I. C. F. Ipsen, D. J. Lee, *Determinant Approximations*.
    - 확인 상태: 미확인 (웹 검색 요약으로 서지 및 요지만 확인, 원문 직접 열람 불가)

---

### 3. 알려진 한계, 반례 구조 및 불가능성 결과

- **trace 무관 상계(Specht 비율)의 극한 붕괴**: $\mu \to m^+$ 또는 $\mu \to M^-$일 때 실제 gap $G(A) \to 0$이지만 trace 무관 상계 $\log S(M/m)$은 양의 상수로 남아 상계/실제 비율이 발산한다.
- **1차 모멘트 상계(Lah-Ribarič)의 최적성과 분산 소멸 시 한계**: 고정된 $(m, M, \mu)$에서 모든 고유값이 $\{m, M\}$에 놓인 2점 분포가 등호를 달성하므로, 분산 정보 없이는 이 상계를 개선할 수 없다. 반대로 $v \to 0$인 전형적 스펙트럼에서는 $G(A) = O(v)$로 감소하지만 1차 모멘트 상계는 0으로 가지 않아 매우 느슨해진다.
- **단순 2차 도함수 상계 $\frac{v}{2m^2}$의 특이 극한($m \to 0^+$) 폭발**: $\phi''(x) = 1/x^2$의 전역 최댓값 $1/m^2$를 쓰는 단순 곡률 상계는 $m \to 0^+$에서 $O(1/m^2)$로 발산하지만, 실제 $G(A)$는 최대 $O(\log(1/m))$로만 증가하므로 특이 영역에서 비율이 발산한다.
- **2차 모멘트 제약 하 확률측도 공간의 불가능성 한계**: Karlin-Studden 이론 및 Gauss-Radau 구적법에 따르면, 고정된 $(m, M, \mu, v)$에서 끝점 $m$과 하나의 내부점을 지지점으로 하는 2점 확률분포가 $\mathbb{E}[\log X]$의 정확한 하한(즉 $G(A)$의 정확한 상한)을 달성한다. 따라서 연속 확률측도 기준에서는 이 2점 Gauss-Radau 상계보다 엄밀히 더 강한 보편 상계가 존재할 수 없다.

---

### 4. 주요 증명 기법 및 열린 문제 (연구 여지)

- **주요 증명 기법**:
  1. 볼록 함수의 할선(secant) 상계 및 극점(extreme-point) 표현 (Lah-Ribarič).
  2. Taylor 전개와 보조함수 단조성 분석 (Liao-Berg, Gao 등).
  3. Riemann-Stieltjes 적분, 직교다항식 및 Gauss-Radau/Gauss-Lobatto 구적법 (Bai-Golub, Golub-Meurant).
  4. Tchebycheff 시스템과 Markov-Krein 정준 표현 (Karlin-Studden).
  5. Grüss 형 부등식과 왜도/첨도 보정 (Mishra 2026).
- **열린 문제 및 본 계획서의 유망 방향**:
  1. **유한 차원 $n$의 이산 정수 중복도 제약**: 연속 확률측도의 극값 2점 분포는 가중치 $p \in (0, 1)$을 요구하지만, $n \times n$ 행렬의 고유값 분포는 $k/n$ 형태의 이산 가중치만 허용한다. $n$에 명시적으로 의존하는 비점근 보정항과 등호 조건은 고전 연속 상계를 엄밀히 개선할 수 있는 경로다.
  2. **특이 극한($m \to 0^+$)에서 비율 유계성을 유지하는 닫힌형 분산 상계**: 단순 $\frac{v}{2m^2}$과 달리 $m \to 0^+$, $\mu \to m$, $v \to 0$ 모든 극한에서 $B(n)/G(A)$ 비율이 유계로 유지되는 2차 모멘트(또는 스펙트럼 대칭성 결합) 상계와 등호 조건의 통합적 특성화.

---

### 검색어

1. `"Jensen gap" "log" variance upper bound eigenvalues OR "Liao" "Berg" "Sharpening Jensen"`
2. `"log det" OR "log-determinant" "trace" "Frobenius" OR "variance" upper bound eigenvalues "[m, M]" OR "Bai" "Golub"`
3. `"reverse AM-GM" OR "Specht" ratio "mean" OR "variance" "Cartwright" "Field" OR "Lah-Ribaric" log`
4. `"Jensen's inequality" "variance" "upper bound" "log" arXiv 2020..2026`
5. `"Bai" "Golub" 1997 "Bounds for the trace of the inverse and the determinant" "log det" formula OR "Theorem"`
6. `"Liao" "Berg" "1707.08644" OR "Sharpening Jensen's Inequality" "h(x" OR "log"`
7. `"Lah-Ribaric" OR "converse of Jensen's inequality" "log" "[m, M]" OR "Specht" "trace" "determinant"`
8. `"Bai" "Golub" "determinant" "Frobenius" OR "mu_1" "mu_2" "Gauss-Radau" "log"`
9. `"Liao" "Berg" "h(x" "phi(x)" "variance" "Sharpening Jensen"`
10. `"Specht" 1960 "elementaren Mittel" AND "Cartwright" "Field" 1978 "refinement of the arithmetic mean" AND "Lah" "Ribaric" 1973`
11. `"arXiv:2502.03988" OR "arXiv:2601.05030" OR "arXiv:1712.05267"`
12. `"Ipsen" "Lee" "Determinant approximations" OR "Bai" "Golub" "log det" "Gauss-Radau" "alpha" "beta"`
13. `"Karlin" "Studden" "Tchebycheff" OR "Markov-Krein" "log" moment bound "[m, M]" OR "extremal distribution" "mean" "variance"`
14. `"Jensen gap" "symmetric" distribution OR "discrete" "n" "eigenvalues" "log" upper bound variance`
