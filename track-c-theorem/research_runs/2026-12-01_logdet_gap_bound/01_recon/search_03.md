SUMMARY: 고정 트레이스 상계와 평균·분산을 함께 쓰는 최적 상계는 모두 선행연구에 있다. 특히 Sao의 SPD 로그행렬식 논문에 계획서의 평균·분산 상계와 같은 폐형식이 나온다. 고유값의 가중치가 모두 \(1/n\)이라는 제약까지 반영한 일반적인 유한 차원 최적값과 등호 조건은 이번 검색에서 확인하지 못했다.

## DISCOVERY: 확인한 선행연구

- **고정 트레이스 상계.** \(t=(\mu-m)/(M-m)\)이면 \(G(A)\le B_\mu=\log\mu-(1-t)\log m-t\log M\). 정리 5.1에 \(-\log\)를 적용한 결과다. 등호는 고유값이 모두 구간 끝점에 있을 때 성립하므로 \(nt\)가 정수여야 한다. **열어서 확인.** [Denuit·Lefèvre·Shaked, 1998, *The s-convex orders among real random variables, with applications*, 정리 5.1](https://files.ele-math.com/articles/mia-01-56.pdf#page=16)
- **트레이스 없는 최적 기준선.** \(B_\mu\)를 \(\mu\)에 대해 최대화하면 \(\log S(M/m)\)을 얻는다. 최대점은 \(\mu=(M-m)/\log(M/m)\)이므로 모든 트레이스에서 엄격히 개선된다는 주장은 성립하지 않는다. **열어서 확인.** [Furuichi·Yanagi·Moradi, 2023, *Mathematical Inequalities on Some Weighted Means*, 식 (1.2), DOI 10.7153/jmi-2023-17-30](https://researchmap.jp/read0017259/published_papers/43294060/attachment_file.pdf#page=1)
- **평균·분산을 고정한 최적 상계.** \(\mu>m\)이면 \(b=\mu+v/(\mu-m)\), \(p=v/((\mu-m)^2+v)\)에 대해 \(G(A)\le B_v=\log\mu-p\log m-(1-p)\log b\). 정리 5.2의 두 점 분포를 \(\log\)에 적용하면 얻는다. \(0<v<(\mu-m)(M-\mu)\)이면 \(B_v<B_\mu\)다. **열어서 확인.** [Denuit·Lefèvre·Shaked, 1998, *The s-convex orders among real random variables, with applications*, 정리 5.2](https://files.ele-math.com/articles/mia-01-56.pdf#page=17)
- **SPD 문제에 직접 적용한 최근 결과.** Sao는 스펙트럼 하한과 첫 두 트레이스 거듭제곱으로 위의 \(B_v\)와 동치인 기하평균 하계를 제시한다. 일반 확률측도로 완화한 값과 유한 차원 최적값의 관계도 명시한다. **열어서 확인.** [Piyush Sao, 2026, *What Trace Powers Reveal About Log-Determinants: Closed-Form Estimators, Certificates, and Failure Modes*, §7.4–7.5, arXiv:2601.12612](https://arxiv.org/html/2601.12612v1#S7.SS5)
- **유한 차원의 기존 최적해와 특이 극한.** Rodin의 정리에서 \(\sqrt v/\mu<1/\sqrt{n-1}\)이면 곱을 최소화하는 스펙트럼은 \(\mu-\sqrt{(n-1)v}\) 하나와 \(\mu+\sqrt{v/(n-1)}\)의 반복이다. 이 스펙트럼이 \([m,M]\)에 들어오면 계획서에도 그대로 최적이다. 양의 고유값 조건만 두고 임곗값에 도달하거나 넘으면 가능한 분산 범위에서 곱의 하한은 영이다. **열어서 확인.** [Burt Rodin, 2017, *Variance and the Inequality of Arithmetic and Geometric Means*, 정리 1, arXiv:1409.0162](https://arxiv.org/pdf/1409.0162#page=3)
- **초기 평균·분산 문헌.** 평균·분산을 이용한 Jensen형 부등식을 다룬다는 서지와 초록은 확인했다. 로그 특수화와 등호 조건은 **미확인**이다. [A. O. Pittenger, 1990, *Sharp Mean-Variance Bounds for Jensen-Type Inequalities*, DOI 10.1016/0167-7152(90)90001-N](https://doi.org/10.1016/0167-7152(90)90001-N)

## NEXT: 증명과 검증에 남는 문제

- **증명 기법과 등호.** \(\log x\)를 \(m\)에서 보간하고 \(b\)에서 접하는 이차 Hermite 다항식으로 아래에서 누르면 \(B_v\)를 직접 얻는다. 보간 오차의 부호는 \((\log x)'''>0\)과 \((x-m)(x-b)^2\ge0\)에서 따르므로, \(v>0\)일 때 등호는 \(m\)이 정확히 \(np\)번, 나머지는 \(b\)일 때 성립한다.
- **유한 차원에서 개선할 지점.** \(np\)가 정수가 아니고 지정된 모멘트를 실현하는 스펙트럼이 존재하면, 가능 집합의 콤팩트성과 위 등호 조건에 의해 실제 최댓값은 \(B_v\)보다 엄격히 작다. 이 차이를 계산하는 폐형식과 극값 스펙트럼이 후속 정리 후보다. 평균만 고정하면 상자와 합 제약의 꼭짓점에서 내부 고유값이 최대 하나라는 사실로 유한 차원 최댓값을 바로 구할 수 있다.
- **차원과 특이 극한.** \(v>0\)이고 \([m,M]\)을 고정하면 Taylor 나머지로 \(v/(2M^2)\le G(A)\le B_v\le v/(2m^2)\)를 얻으므로 \(B_v/G(A)\le(M/m)^2\)는 차원과 무관하다. 같은 비상수 스펙트럼에 느슨한 하한 \(m\downarrow0\)을 주면 \(B_v/G(A)\)는 발산한다. 스칼라 행렬에서는 \(B_v=G(A)=0\)이므로 등호는 차이로 검사해야 한다.

파일 변경과 수치 실험 없이 문헌과 해석적 귀결만 확인했다. 계획서의 차원별 최대 비율은 검증 전이다.

## 검색어

실제로 사용한 주요 검색어다.

- `sharp Jensen gap log fixed mean variance bounded random variable lower endpoint two point distribution moment problem logarithm`
- `reverse Jensen inequality log arithmetic geometric mean fixed variance mean sharp bound Edmundson Madansky Specht`
- `minimum product fixed sum bounded variables fixed mean concave log majorization eigenvalues determinant sharp trace bounds`
- `Denuit Lefevre Shaked 1998 s convex orders continuous distributions extremal two moments lower endpoint principal representations`
- `"Sharp mean-variance bounds for Jensen-type inequalities" full pdf Pittenger 1990`
- `"Edmundson" "Bounds on the expectation of a convex function" 1956 RAND Madansky 1959`
- `Rodin variance geometric mean sharp lower bound arithmetic geometric mean variance n Rodin arxiv`
- `Wolkowicz Styan bounds for eigenvalues using traces 1980 pdf minimum eigenvalue Laguerre Samuelson`
- `equal weight moment problem extremal sum log trace lower spectral bound determinant given trace and trace square min box constraints product minimum`
- `"equal weights" "moment" "3-convex" extremal empirical distribution minimum bound`
- `"What Trace Powers Reveal About Log-Determinants" finite n lower upper moment bounds Sao quantization`