# 선행연구 조사 1번 (트랙 C): SPD 로그행렬식 Jensen gap의 상계

## 결론

계획서의 두 정리는 모두 이미 증명되어 있다.

- **1차 모멘트(trace) 상계:** 고전적인 Edmundson–Lah–Ribarič 부등식을 −log에 적용한 것과 같다.
- **분산을 넣은 상계:** Bai–Golub(1996) Theorem 2와 같다. 이 정리는 Gauss–Radau 구적법으로 유도되고, 입력은 n, tr A, ‖A‖_F², 그리고 최소 고유값 하한 α다.
- **trace 없이 [m, M]만 쓰는 최적 상계:** log S(h)다. S(h)는 Specht 비, h = M/m이다.

남은 새로움 후보는 하나다. 고유값이 정확히 n개(가중치 1/n씩)라는 제약에서의 정확한 최댓값과 등호 조건, 그리고 그 값이 n에 따라 연속 분포의 극값에 어떻게 다가가는지다. 이 부분을 직접 다룬 문헌은 찾지 못했다. 다만 "없다"고 확인한 것이 아니라 찾지 못했다는 뜻이다.

## 1. 계획서의 정리와 같거나 더 강한 기존 결과

1. **Bai & Golub, "Bounds for the Trace of the Inverse and the Determinant of Symmetric Positive Definite Matrices", Annals of Numerical Mathematics 4 (1996/97) 29–38.** 확인 상태: 열어서 확인(PDF 5쪽).
   - Theorem 2의 가정은 μ1 = tr A, μ2 = ‖A‖_F², λ(A) ⊂ [α, β]다.
   - 하계는 [ln α, ln t̲]·[[α, t̲], [α², t̲²]]⁻¹·[μ1, μ2]ᵀ ≤ tr(ln A)이고, t̲ = (αμ1 − μ2)/(αn − μ1)이다. 상계는 β와 t̄로 같은 꼴이다.
   - 내 계산(출처 아님): 정규화하면 t̲ = μ + v/(μ − m)이다. 이 하계는 그대로 G ≤ log μ − [v·log m + (μ−m)²·log(μ + v/(μ−m))] / [(μ−m)² + v]가 된다. 즉 계획서의 "분산을 넣은 강화판"이 이미 이 정리 안에 있다.
   - Pei 행렬 A = τI + uuᵀ에서는 상계와 하계가 모두 정확값과 같다고 논문에 적혀 있다(Example 1). 이것이 등호 사례다.
   - 구현: matfree의 `baigolub96_logdet_spd`(https://pnkraemer.github.io/matfree/API_documentation/bounds). 열어서 확인.

2. **van Eekelen, Hanasusanto, Hasenbein, van Leeuwaarden, "Second-order bounds for the M/M/s queue with random arrival rate", arXiv:2310.09995 (2023).** 확인 상태: HTML v1 본문을 확인(subagent 경유).
   - Lemma 2: 평균 m, 분산 σ², 지지 [x̲, x̄]가 주어지면 E φ(X)의 tight 상계는 2점 분포에서 달성된다. φ′가 오목하면 그 2점은 {x̲, m + σ²/(m − x̲)}이다.
   - φ = −log이면 φ′ = −1/x는 오목하다. 그래서 위 Bai–Golub 하계가 (μ, v, m)만 주어진 연속 분포 집합에서 sharp하다. 이 연결은 내 추론이다.

3. **Timpanaro, "A convex analysis approach to tight expectation inequalities", arXiv:2102.12352 (2021).** 확인 상태: 부분 확인(subagent 경유).
   - Theorem 4.1: g′이 강볼록이면, 평균과 분산이 주어진 [a, b] 위 분포에서 E g의 sharp 상하계를 닫힌 꼴로 준다. 극값은 2점 분포 {a, λ + σ²/(λ − a)} 또는 b쪽의 대응 분포다.
   - 2번과 같은 구조다. log나 기하평균에 적용한 부분은 미확인이다.

4. **Edmundson–Lah–Ribarič 부등식(Lah & Ribarič 1973; Beesack & Pečarić의 일반형).** Krnić, Mikić, Pečarić, "Strengthened converses of the Jensen and Edmundson–Lah–Ribarič inequalities", Adv. Oper. Theory 1 (2016) 104–122, doi:10.22034/aot.1610.1040의 식 (1.2)로 확인. 확인 상태: 열어서 확인(1–3쪽).
   - A(φ(f)) ≤ (M − A(f))/(M − m)·φ(m) + (A(f) − m)/(M − m)·φ(M).
   - φ = −log에 넣으면 trace 상계 G ≤ log μ − p·log m − (1−p)·log M, p = (M − μ)/(M − m)이 나온다.
   - 1973년 원 논문은 미확인이다.

5. **Jakšić & Pečarić의 차이형 역부등식.** Krnić 외(2016)의 식 (1.3)–(1.7)에 인용되어 있다. 확인 상태: 인용문으로 확인, 원문은 미확인.
   - Jensen gap ≤ (M − A f)(A f − m)·sup Ψ_φ(t; m, M).
   - (1.6)에는 A[(M − f)(f − m)] 항이 있다. 정규화하면 이 항은 (M − μ)(μ − m) − v다. 분산이 들어간 역부등식이 이미 있다는 뜻이다.

6. **Simic, "On an upper bound for Jensen's inequality", JIPAM 10(2) (2009) Art. 60.** 확인 상태: 열어서 확인(1–4쪽).
   - Theorem 2.1: Jensen gap ≤ max_p [p f(a) + q f(b) − f(pa + qb)].
   - −log에 적용하면 A/G ≤ S(t)이고, S(t) = t^{1/(t−1)} / (e·log t^{1/(t−1)})다(Theorem 2.3, Remark 2). Specht 비가 가중 A–G 부등식의 최적 상수라고 명시한다.
   - 증명의 중간 단계가 바로 4번의 trace 상계다(p를 μ로 고정한 경우).
   - 함께 실린 비교 상계: exp((b−a)²/(4ab)), (a+b)²/(4ab)(Kantorovich형), Dragomir의 (1/4)(b−a)(f′(b) − f′(a)).

7. **Liao & Berg, "Sharpening Jensen's Inequality", arXiv:1707.08644; The American Statistician 73(3) (2019) 278–281, doi:10.1080/00031305.2017.1419145.** 확인 상태: arXiv 본문 확인(subagent 경유).
   - inf h·Var ≤ gap ≤ sup h·Var이고, h(x; μ) = [φ(x) − φ(μ)]/(x − μ)² − φ′(μ)/(x − μ)이다.
   - Example 2(기하평균): exp{S²·h(b; x̄)} ≤ x̄/x̄_g ≤ exp{S²·h(a; x̄)}.
   - 분산에 선형이지만 sharp하지 않다. 2번의 2점 극값보다 느슨하다(내 판단).

## 2. 관련 경계와 기법

- **Gao, Sitharam, Roitberg, "Bounds on the Jensen Gap, and Implications for Mean-Concentrated Distributions", arXiv:1712.05267; Aust. J. Math. Anal. Appl. 16(2) (2019).** 확인 상태: 부분 확인.
  - 중심 절대모멘트로 gap의 상계를 준다.
  - log 예: X ≥ a, E X = 1일 때 |J| ≤ [(a − 1 − log a)/(1 − a)²]·σ².
  - 등호 조건은 없고, 차수가 최적이라는 것만 보인다.
- **Mazur 외, "Tight Bounds for Jensen's Gap…", arXiv:2502.03988, CIKM '25.** 확인 상태: 부분 확인.
  - −log의 gap ≤ E X·E X⁻¹ − 1, 그리고 고차 모멘트 급수 상하계(Theorem 4).
  - 유계 지지나 log det 응용은 없다.
- **Wolkowicz & Styan, "Bounds for eigenvalues using traces", LAA 29 (1980) 471–506.** 확인 상태: 미확인(검색 요약만 봄).
  - tr A와 tr A²로 λ_min, λ_max를 √(n−1) 계수로 가둔다.
  - 이 결과를 쓰면 m, M을 (μ, v, n)으로 대체할 수 있다.
- **Tung, Math. Comp. 29 (1975), AM − GM 차이의 n 의존 sharp 상하계.** 확인 상태: 미확인(AMS 403).
  - 유한 n 극값 문제의 직접 선행연구일 수 있으니 원문을 확보해야 한다.
- **Aliyev, arXiv:2405.11947; Mediterr. J. Math. 22, 163 (2025).** 확인 상태: 부분 확인.
  - n변수 평균비의 극값을 다룬다.
  - 기법: 극값에서 서로 다른 값이 최대 둘이라는 축약, 즉 (n−1)개는 x, 1개는 나머지.
  - 유한 n 문제에 쓸 수 있는 기법이다.

## 3. 증명 기법 요약

- **선형 보간(현 아래 놓임) → Lah–Ribarič:** trace 상계의 표준 증명이다.
- **Gauss–Radau 구적법과 나머지 항의 부호(Bai–Golub):** (ln)‴ = 2/λ³ > 0이므로 고정 노드를 α로 두면 하계가 된다.
- **모멘트 문제와 쌍대성(Krein–Nudel'man, van Eekelen Lemma 2):** φ′의 볼록성에서 2점 극값과 sharpness가 나온다.
- **Taylor 나머지 기울기 h(x; μ)의 단조성(Liao–Berg):** φ′가 볼록이나 오목이면 h가 단조다.

## 4. 반례와 불가능성, 그리고 열린 부분

- **trace 없이 [m, M]만 쓰면** log S(h)보다 나은 상계는 없다(Simic Remark 2). 따라서 "trace-free보다 엄격히 tighter"라는 목표는 μ를 쓰기만 하면 자동으로 성립한다. 새로움으로 주장하기 어렵다.
- **유한 n 문제(열린 부분 후보):** n개 고유값에 균등 가중치 1/n이 붙으면 2점 극값의 가중치 v/((μ−m)² + v)가 k/n 꼴이 아닐 수 있다. 그때는 Bai–Golub 상계가 정확히 달성되지 않는다.
  - n이 커질 때 "상계/실제 최댓값" 비가 1로 가는 속도, 그리고 정확한 유한 n 극값(값 셋 이하 구성)의 등호 조건을 다룬 문헌은 이번 조사에서 찾지 못했다.
  - 계획서의 "n 두 배 시 tightness" 검증을 이론으로 뒷받침하려면 이 부분이 실질적인 새 내용이 될 수 있다.
- **반례 사냥에서 쓸 사실:** Bai–Golub 상계는 v = (M − μ)(μ − m)에서 Lah–Ribarič 상계로 돌아간다(내 계산, 수치 확인 필요). v → 0이면 0으로 간다. 이 두 경계가 4범주 프로브의 extreme과 equality 사례로 바로 쓸 수 있다.

## 5. 미확인 항목

Lah & Ribarič(1973) 원문, Tung(1975), Wolkowicz–Styan(1980) 본문, Simic(2008) JMAA 원문, Timpanaro의 power-mean 절은 열어 보지 못했다. Tung(1975)은 유한 n 문제와 가장 가까워 보이므로 원문을 먼저 확보할 것을 권한다.

## 검색어

- Bai Golub bounds for the trace of the inverse and the determinant of symmetric positive definite matrices
- Lah-Ribarič inequality converse Jensen bounded interval logarithm Specht ratio
- bounds on the Jensen gap variance mean-concentrated distributions arXiv
- Simic global upper bound for Jensen's inequality
- Liao Berg "Sharpening Jensen's inequality" American Statistician variance
- upper bound expectation of concave function given mean variance bounded support three-point extremal distribution Chebyshev Markov Krein log
- Wolkowicz Styan bounds for eigenvalues using traces determinant
- reverse arithmetic geometric mean inequality eigenvalues determinant trace Kantorovich Specht ratio matrix log det upper bound
- maximum ratio arithmetic mean geometric mean n numbers in [a,b] finite n sharp bound extremal "n" numbers Kantorovich discrete

Sources:
- [Bai & Golub PDF](https://wiki.helsinki.fi/xwiki/bin/download/mathstatKurssit/Syksy%202014/Computational%20statistics%2C%20fall%202014/WebHome/Bounds_for_the_Trace_of_the_Inverse_and_the_Determinant_of_Symmetric_Positive_Definite_Matrices.pdf?rev=1.1)
- [matfree bounds](https://pnkraemer.github.io/matfree/API_documentation/bounds)
- [arXiv:2310.09995](https://arxiv.org/abs/2310.09995)
- [arXiv:2102.12352](https://arxiv.org/abs/2102.12352)
- [Krnić–Mikić–Pečarić AOT 2016](https://www.maths.tcd.ie/EMIS/journals/AOT/aot-v1n1a5.pdf)
- [Simic JIPAM 2009](https://www.maths.tcd.ie/EMIS/journals/JIPAM/article1116.html)
- [arXiv:1707.08644](https://arxiv.org/abs/1707.08644)
- [arXiv:1712.05267](https://arxiv.org/abs/1712.05267)
- [arXiv:2502.03988](https://arxiv.org/abs/2502.03988)
- [arXiv:2405.11947](https://arxiv.org/abs/2405.11947)
- [Tung 1975 (미확인)](https://www.ams.org/journals/mcom/1975-29-131/S0025-5718-1975-0393393-9/)
- [Wolkowicz–Styan (미확인)](https://portal.mardi4nfdi.de/wiki/Publication:1140142)
