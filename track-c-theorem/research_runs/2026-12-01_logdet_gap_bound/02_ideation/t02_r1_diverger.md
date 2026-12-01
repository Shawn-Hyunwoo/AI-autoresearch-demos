문헌 조사에서 1차 모멘트 상계 $B_\mu$ (Lah-Ribarič 1973, Denuit 외 1998)와 연속 2차 모멘트 상계 $B_v$ (Bai-Golub 1997, Denuit 외 1998, van Eekelen 외 2023, Sao 2026), 그리고 구간 제약 없는 유한 차원 $n$ 상계 (Rodin 2017)가 이미 증명됨을 확인했다. 따라서 고유값 분산과 2차 모멘트 정교화 관점에서, 기존 결과가 비워 둔 핵심 미해결 영역을 정확히 해결하는 4개의 정리 후보를 제안한다.

---

### 후보 1

- **id**: `D2_A`
- **title**: 구간 $[m, M]$ 제약 하 유한 차원 $n$ 2차 모멘트 정밀 양자화 양측 경계 및 $O(1/n)$ 양자화 격차 정리
- **정리 진술 및 가정**:
  - **가정**: $n \ge 2$인 $n \times n$ SPD 행렬 $A$의 고유값이 $\lambda_1 \le \dots \le \lambda_n \in [m, M]$ ($0 < m < M$)에 놓이고, 정규화 대각합 $\mu = \frac{1}{n}\operatorname{tr}(A)$와 고유값 분산 $v = \frac{1}{n}\sum_{i=1}^n (\lambda_i - \mu)^2 > 0$이 주어졌다고 하자 ($v = 0$이면 $G(A) = 0$).
  - **정의**: $d := \mu - m > 0$, $p := \frac{v}{d^2 + v} \in (0, 1)$이라 두자. 실현 가능한 임의의 스펙트럼은 항상 $np \le n - 1$을 만족한다.
    - $np = n - 1$이면 $k := n - 1$, $a_k := n\mu - (n-1)m$으로 두고 $B_{n,v}^{\mathrm{exact}} := \log\mu - \frac{n-1}{n}\log m - \frac{1}{n}\log a_k$라 한다.
    - $0 < np < n - 1$이면 $k := \lfloor np \rfloor \in \{0, \dots, n-2\}$, $r := n - 1 - k \ge 1$, $\theta := np - k \in [0, 1)$이라 두고,
      $$\mu_k := \frac{n\mu - km}{n-k}, \qquad v_k := \frac{n(d^2 + v)}{(n-k)^2}\theta, \qquad a_k := \mu_k - \sqrt{r v_k}, \qquad b_k := \mu_k + \sqrt{\frac{v_k}{r}}$$
      로 정의한다. 대칭적으로 $d_+ := M - \mu$, $q := \frac{v}{d_+^2 + v}$, $j := \lfloor nq \rfloor$, $r_+ := n - 1 - j$, $\theta_+ := nq - j$에 대해 $\mu_j^+ := \frac{n\mu - jM}{n-j}$, $v_j^+ := \frac{n(d_+^2+v)}{(n-j)^2}\theta_+$, $a_j^+ := \mu_j^+ - \sqrt{v_j^+ / r_+}$, $b_j^+ := \mu_j^+ + \sqrt{r_+ v_j^+}$를 정의한다 ($nq = n-1$은 대칭 경계로 처리).
  - **진술**:
    1. **자동 실현 가능성**: $(n, m, M, \mu, v)$를 만족하는 스펙트럼이 하나라도 존재하면 $m < a_k \le b_k \le M$과 $m \le a_j^+ \le b_j^+ < M$이 자동으로 성립한다.
    2. **유한 차원 $n$ 정확 양측 경계**:
       $$B_{n,v}^{\mathrm{low}} := \log\mu - \frac{r_+}{n}\log a_j^+ - \frac{1}{n}\log b_j^+ - \frac{j}{n}\log M \le G(A) \le \log\mu - \frac{k}{n}\log m - \frac{1}{n}\log a_k - \frac{r}{n}\log b_k =: B_{n,v}^{\mathrm{exact}}.$$
       상계 등호는 스펙트럼이 $(\underbrace{m,\dots,m}_k, a_k, \underbrace{b_k,\dots,b_k}_r)$일 때(치환 제외 유일), 하계 등호는 $(\underbrace{a_j^+,\dots,a_j^+}_{r_+}, b_j^+, \underbrace{M,\dots,M}_j)$일 때 성립한다.
    3. **기존 정리 통합 및 엄밀 개선**: $np < 1$이면 $k=0$으로 Rodin(2017, 정리 1)과 정확히 일치하고, $np \in \mathbb{Z}$이면 $\theta = 0$으로 Bai-Golub(1997) / Denuit 외(1998) / Sao(2026)의 $B_v$와 일치한다. $np \notin \mathbb{Z}$이면 항상 $B_{n,v}^{\mathrm{exact}} < B_v \le B_\mu \le \log S(M/m)$으로 엄밀히 강하다.
    4. **비점근 $O(1/n)$ 양자화 격차와 차원 무관 비율 유계성**: 고정된 $(m, \mu, v)$에서 $b := \mu + v/d$, $\rho := m/b \in (0, 1)$일 때,
       $$n\big(B_v - B_{n,v}^{\mathrm{exact}}\big) = \sum_{s=3}^\infty \frac{(1-\rho)^s}{s}\,\theta\big(1 - \theta^{(s-2)/2}\big) + O(n^{-1})$$
       가 성립하며, $\theta \in (0, 1)$에서 선도 계수가 엄밀히 양수이다. 또한 임의의 $n \ge 2$와 실현 가능한 스펙트럼에 대해 $B_{n,v}^{\mathrm{exact}} / G(A) \le B_{n,v}^{\mathrm{exact}} / B_{n,v}^{\mathrm{low}} \le (M/m)^2$로 차원 $n$에 무관하게 유계이다.
  - **일반성과 현실적 의미**: 연구 계획서가 요구하는 가정($(n, m, M, \mu, v)$)을 단 하나도 추가하지 않고, 세 문헌 조사자 모두가 열린 문제로 지목한 "$np \notin \mathbb{Z}$이면서 $\mu - \sqrt{(n-1)v} < m$인 유한 차원 $n$ 구간 제약 영역"의 정확한 최댓값과 최솟값을 폐형식으로 완전히 해결한다. 소규모 또는 중규모 블록 공분산, 커널 부행렬, 가우시안 프로세스 국소 블록의 로그행렬식 인증에서 연속 완화 $B_v$의 이산 과대평가를 정확히 제거한다.
- **mechanism**:
  - **3변수 Vieta 3차 다항식 근 이동 기하 (대수기하적 섭동 환원)**: 임의의 세 좌표 $(x_1, x_2, x_3)$의 합 $e_1$과 제곱합($e_2$ 고정)을 유지하면, $g(t) := t^3 - e_1 t^2 + e_2 t$에 대해 곱 $e_3 = x_1 x_2 x_3$의 감소는 곡선 $g(t) - e_3 = 0$을 위로 평행이동시키는 것과 동치이다. $m < x_1 \le x_2 < x_3 \le M$인 임의의 세 좌표는 $e_3$를 미소량 $\epsilon > 0$만큼 줄일 때 세 근이 모두 $(m, M)$ 내부에 머물며(이중근 $x_1 = x_2$는 국소 최댓값이므로 두 실근으로 분리되고 $x_3$는 왼쪽으로 이동) 곱을 엄밀히 감소시킨다. 이로써 모든 비극단 배치가 즉시 배제되고 전역 최솟값의 형태가 $(m,\dots,m, a, b,\dots,b)$로 유일하게 축약된다.
  - **정수 중복도 유일성 및 상한 자동 충족**: $m$으로 평행이동한 2차 모멘트 방정식에서 $v_k \ge 0 \iff k \le np$이고 $a_k \ge m \iff (n-k)(np - k - 1) \le 0 \iff k \ge np - 1$이 인수분해로 얻어져 $k = \lfloor np \rfloor$가 유일하게 결정된다. 또한 $(m,\dots,m, a_k, b_k,\dots,b_k)$ 자체가 구간 $[m, b_k]^n$ 위에서 평균 $\mu$를 갖는 분산 최대화 극점이므로, $[m, M]$ 실현 가능성에서 분산 최댓값 단조성에 의해 $b_k \le M$이 자동 증명된다. 역방향($e_3$ 증가) 적용으로 하계 $B_{n,v}^{\mathrm{low}}$도 동일하게 얻는다.
- **Known Approaches와의 차이**:
  - Karlin-Studden / Denuit 외의 반무한 선형계획 쌍대성과 Tchebycheff 정준 표현은 연속 확률측도에만 적용되어 $1/n$ 균등 가중치의 정수 제약($np \notin \mathbb{Z}$)을 처리하지 못한다.
  - Bai-Golub / Sao의 2차 Hermite 보간 다항식은 연속 2점 분포에서만 등호가 닫히므로 $np \notin \mathbb{Z}$일 때 원리적으로 비달성이다.
  - Rodin(2017)의 대칭화 축약은 하한 $m$이 없는 양수 조건($k = 0$, 즉 $np < 1$)에서만 유효하다.
  - 본 접근은 대칭다항식 판별식(Vieta 3차 곡선)의 근 이동이라는 대수기하 구조를 도입해 상자 제약 $[m, M]$과 $1/n$ 정수 제약을 동시에 정확히 푼다.
- **pilot_setup**:
  - `numpy`와 `scipy.optimize`만 사용하여 CPU에서 수 초 내에 실행한다.
  - 차원 $n \in \{4, 8, 16, 32, 64\}$에 대해 4대 검증 범주(`extreme`: 양 끝점 및 $k, k\pm 1$ 집중 스펙트럼, `singular`: $m \to 0^+$, $m \to M$, $\mu \to m$, $np \to \mathbb{Z}^\pm$, `equality`: 이론 극값 스펙트럼 $\lambda^{(u)}, \lambda^{(l)}$ 직접 생성 및 모멘트 오차 점검, `typical`: 균등/로그균등/베타 분포 샘플)를 각 수천 건 생성한다.
  - 각 스펙트럼에서 `G(A)`를 `-mean(log1p((lam - mu)/mu))`로 계산하고 `B_{n,v}^{low} <= G(A) <= B_{n,v}^{exact} <= B_v` 위반 건수, $b_k \le M$ 위반 건수, 그리고 차원 배증($n = 8, 16, 32, 64$) 시 $\max B_{n,v}^{\mathrm{exact}} / G(A)$와 $n(B_v - B_{n,v}^{\mathrm{exact}})$의 이론 급수 일치 여부를 측정한다.
- **kill_if**:
  - 수치 허용오차($10^{-11}$)를 넘어 $G(A) > B_{n,v}^{\mathrm{exact}}$, $G(A) < B_{n,v}^{\mathrm{low}}$, 또는 실현 가능 스펙트럼에서 $b_k > M$인 반례가 1건이라도 발견되면 즉시 폐기한다.
  - **핵심 반증 대조군**: $np$가 반정수($k + 0.5$) 근처이고 $v$가 이산 실현 가능 최댓값 $v_{\max}(n, m, M, \mu)$에 근접한 경계 스펙트럼(여기서는 $b_k \to M$과 $a_k \to m$이 동시에 시험된다) 및 SLSQP 수치 최적화로 찾은 최악 스펙트럼.
- **실패 위험**:
  - **수치 상쇄 오차 ($m \to M$ 및 $v \to 0^+$)**: `repo_scan`에 지적된 `log(mean) - mean(log)`의 상쇄 오차를 피하기 위해 실제 gap과 경계 모두 `log1p((x - mu)/mu)` 형태로 계산한다.
  - **정수 경계 반올림 오류 ($np \approx \mathbb{Z}$)**: 부동소수점 오차로 $np$가 정수보다 $10^{-15}$ 작아져 $k$가 1 작게 잡히면 $\theta \approx 1$이 되어 $a_k$가 $m$ 근처에서 근사 손실이 생길 수 있다. 증명에서는 $\theta \to 1^-$에서 $B_{n,v}^{\mathrm{exact}}$가 연속임을 보이고, 구현에서는 $np$가 정수에서 $10^{-13}$ 이내이면 $\theta = 0$ 분기로 안정화한다.
  - **특이 극한 비율 발산 (`lit_search` 행 7 함정)**: 고정 스펙트럼에 느슨한 하한 $m \downarrow 0^+$를 주면 $B_{n,v}^{\mathrm{exact}} / G(A)$도 발산하므로, 차원 배증 비율 유계성 검증은 고정 $[m, M]$ 조건(또는 $m = \lambda_{\min}(A)$인 타이트 하한 조건)을 명시해 구분한다.

---

### 후보 2

- **id**: `D2_B`
- **title**: 대척 고유값 쌍 분산 분해와 유한 차원 $n$ 스펙트럼 대칭(및 준대칭) 2차 모멘트 정교화 정리
- **정리 진술 및 가정**:
  - **가정**: $n \ge 2$인 SPD 행렬 $A$의 정렬 고유값 $\lambda_1 \le \dots \le \lambda_n \in [m, M]$ ($0 < m < M$), 평균 $\mu$, 분산 $v > 0$을 두고 $r := \lfloor n/2 \rfloor$라 하자. 대척 쌍 $(\lambda_j, \lambda_{n+1-j})$ ($j=1,\dots,r$)의 중점 $c_j := \frac{\lambda_j + \lambda_{n+1-j}}{2}$ (홀수 $n$이면 $c_{r+1} := \lambda_{r+1}$)와 반폭 $\delta_j := \frac{\lambda_{n+1-j} - \lambda_j}{2} \ge 0$을 정의한다. 중점 벡터 $\tilde{c}$(각 $c_j$를 2회 반복, 홀수 $n$이면 $\lambda_{r+1}$ 1회 포함)에 대해 중점 비대칭 분산 $v_{\mathrm{mid}} := \frac{1}{n}\sum_{i=1}^n (\tilde{c}_i - \mu)^2$과 대칭 퍼짐 분산 $v_{\mathrm{spread}} := \frac{2}{n}\sum_{j=1}^r \delta_j^2$를 둔다.
  - **진술**:
    1. **정확 직교 분해 항등식**: 임의의 SPD 행렬 $A$에 대해
       $$v = v_{\mathrm{mid}} + v_{\mathrm{spread}}, \qquad G(A) = \underbrace{\left(\log\mu - \frac{1}{n}\sum_{i=1}^n \log\tilde{c}_i\right)}_{G_{\mathrm{mid}}(A)} + \underbrace{\left(-\frac{1}{n}\sum_{j=1}^r \log\left(1 - \frac{\delta_j^2}{c_j^2}\right)\right)}_{G_{\mathrm{spread}}(A)}$$
       가 성립한다.
    2. **정확 스펙트럼 대칭 ($\lambda_j + \lambda_{n+1-j} = 2\mu$, 즉 $v_{\mathrm{mid}} = 0$) 하의 유한 차원 $n$ 최적 양측 경계**: $R := \min(\mu - m, M - \mu) < \mu$라 하면 실현 가능한 분산은 $v \le \frac{2r}{n} R^2$로 제약된다(홀수 $n$은 중앙 고유값이 $\mu$에 고정되어 $\frac{n-1}{n}$ 인자만큼 추가 축소). $s := \lfloor \frac{nv}{2R^2} \rfloor \in \{0,\dots,r\}$, $c := \frac{nv}{2} - s R^2 \in [0, R^2)$에 대해
       $$-\frac{r}{n}\log\left(1 - \frac{nv}{2r\mu^2}\right) \le G(A) \le B_{n,\mathrm{sym}}^{\mathrm{exact}} := -\frac{s}{n}\log\left(1 - \frac{R^2}{\mu^2}\right) - \frac{1}{n}\log\left(1 - \frac{c}{\mu^2}\right) \le B_{\mathrm{sym}} := -\frac{v}{2R^2}\log\left(1 - \frac{R^2}{\mu^2}\right).$$
       상계 등호는 $s$개의 쌍 $(\mu - R, \mu + R)$, 1개의 쌍 $(\mu - \sqrt{c}, \mu + \sqrt{c})$, 나머지 고유값이 모두 $\mu$일 때 성립하고, 하계 등호는 모든 $\delta_j = \sqrt{nv/(2r)}$일 때 성립한다.
    3. **$B_v$ 대비 엄밀 개선 및 대수적 조건수 비율 유계성**: 모든 $0 < v < R^2$ (또는 $v = R^2$이고 $M - \mu < \mu - m$)에서 $B_{n,\mathrm{sym}}^{\mathrm{exact}} \le B_{\mathrm{sym}} < B_v(\mu, v, m)$이 엄밀히 성립하며, $m \to 0^+$ 소분산 극한에서 $\log(1/m)$ 발산 계수가 $B_v$ 대비 정확히 $1/2$로 절반 축소된다. 나아가 임의의 $n \ge 2$와 $v > 0$에 대해
       $$\frac{B_{n,\mathrm{sym}}^{\mathrm{exact}}}{G(A)} \le \frac{B_{\mathrm{sym}}}{G(A)} \le \frac{\mu^2}{R^2}\log\left(\frac{\mu^2}{\mu^2 - R^2}\right) = O\left(\log\frac{\mu}{m}\right)$$
       로 차원 $n$과 분산 $v$에 무관하게 조건수의 **로그** 차수로만 유계이다 (일반 스펙트럼의 $O((M/m)^2)$ 대비 지수적 개선).
    4. **$\varepsilon$-준대칭 스펙트럼 확장**: 임의의 SPD 행렬이 $|c_j - \mu| \le \varepsilon < \mu - m$을 만족하면 $\rho_\varepsilon := \min\left(1 - \frac{m}{\mu+\varepsilon}, \frac{M}{\mu-\varepsilon} - 1\right) \in (0, 1)$에 대해
       $$G(A) \le B_{n, v_{\mathrm{mid}}}^{\mathrm{exact}}(\mu, v_{\mathrm{mid}}, \mu - \varepsilon) + \frac{v_{\mathrm{spread}}}{2(\mu - \varepsilon)^2 \rho_\varepsilon^2}\log\left(\frac{1}{1 - \rho_\varepsilon^2}\right)$$
       가 성립하며 $\varepsilon \to 0$에서 $B_{\mathrm{sym}}$으로 연속 수렴한다.
  - **일반성과 현실적 의미**: 연구 계획서 2절이 명시한 "스펙트럼 대칭성 제약"과 문헌 조사의 두 번째 열린 문제(`lit_search` 행 10)를 유한 차원 $n$ 홀짝 효과와 근사 대칭($\varepsilon$-준대칭)까지 포함해 완전히 해결한다. $\mu I + B$ 형태의 이분 그래프 인접/라플라시안 행렬, $2 \times 2$ 블록 교차공분산 행렬(정준상관분석, MIMO 채널 상호정보량), 스핀 대칭 해밀토니안 등 실용 구조 행렬의 스펙트럼은 중심 대칭 또는 근사 대칭을 만족하므로 조건수 제곱 대신 로그 차수의 비율 보장을 얻는다.
- **mechanism**:
  - **통계물리 짝지음(Particle-Hole Pairing) 및 2차 접기(Quadratic Folding) 변환**: 대척 쌍 $(\mu - \delta_j, \mu + \delta_j)$의 곱을 $\mu^2(1 - y_j/\mu^2)$ ($y_j = \delta_j^2 \in [0, R^2]$)로 접으면, 비대칭 볼록 함수 $-\log x$가 대칭 변수 $y \in [0, R^2]$ 위의 엄밀 볼록 증가 함수 $f(y) = -\log(1 - y/\mu^2)$로 변환된다.
  - **단일 합 다면체 극점화 및 $B_v$ 오목성 비교**: $\sum_{j=1}^r y_j = nv/2$ 제약 아래 분리 가능한 엄밀 볼록 함수 $\sum f(y_j)$의 최댓값은 $[0, R^2]^r$ 극점($s$개 $R^2$, 1개 $c$, 나머지 $0$)에서 유일 달성된다. $B_v(\mu, v, m)$이 분포의 볼록 결합 성질에 의해 $v$의 엄밀 오목 함수인 반면 $B_{\mathrm{sym}}(v, R)$은 $v$의 선형 함수이고 양 끝점 $v=0, R^2$에서 $B_{\mathrm{sym}} \le B_v$이므로 내부 전체에서 엄밀 부등식이 한 줄로 증명된다. 일반 행렬에서는 평행사변형 법칙으로 $v = v_{\mathrm{mid}} + v_{\mathrm{spread}}$ 직교 분해를 결합해 중점 하한을 $m$에서 $\mu - \varepsilon$로 끌어올린다.
- **Known Approaches와의 차이**:
  - 기존 문헌(Bai-Golub, Denuit 외, Liao-Berg, Rodin, Sao)은 모두 비대칭 1변수 $-\log x$에 직접 보간이나 모멘트 쌍대성을 적용해 좌측 꼬리($m$ 근처)에 질량이 단독 집중되는 비대칭 극값만 다룬다.
  - 본 접근은 대척 쌍의 평행사변형 분산 분해와 2차 접기 $Y = (X-\mu)^2$를 결합하여, 좌측 끝점 $m$에 질량을 배치할 때 우측 대칭점 $2\mu - m$에도 동일 질량이 강제되는 분산 비용 2배 효과를 정량화하고, 홀수 차원 $n$의 중앙 고정점 효과와 $\varepsilon$-준대칭 섭동까지 비점근 폐형식으로 도출한다.
- **pilot_setup**:
  - $n \in \{7, 8, 15, 16, 31, 32, 63, 64\}$ (홀수와 짝수 차원 모두 포함)에서 대칭 스펙트럼 및 $\varepsilon$-준대칭 스펙트럼을 생성한다.
  - 4대 범주(`extreme`: $s$개 쌍이 $\mu \pm R$에 집중, `singular`: $m \to 0^+$ 및 $R \to \mu^-$, $m \to M$, `equality`: 이론 극값 3점/5점 대칭 스펙트럼, `typical`: 대칭화된 균등/가우시안 절단 스펙트럼 및 약하게 깨진 $\varepsilon$-준대칭 스펙트럼)에서 반례 0건, 홀짝 차원 비교, $B_{n,\mathrm{sym}}^{\mathrm{exact}} / B_v$ 개선 비율, 그리고 $B_{\mathrm{sym}} / G(A)$의 $\frac{\mu^2}{R^2}\log\frac{\mu^2}{\mu^2 - R^2}$ 상계 충족 여부를 검증한다.
- **kill_if**:
  - 대칭 스펙트럼에서 $G(A) > B_{n,\mathrm{sym}}^{\mathrm{exact}}$ 또는 $\varepsilon$-준대칭 스펙트럼에서 확장 상계 위반이 허용오차($10^{-11}$) 이상 1건이라도 발생하거나, $m \to 0^+$에서 $B_{\mathrm{sym}} / G(A)$가 $\frac{\mu^2}{R^2}\log\frac{\mu^2}{\mu^2 - R^2}$를 초과하면 즉시 폐기한다.
  - **핵심 반증 대조군**: 홀수 $n$에서 $v \to \frac{n-1}{n}R^2$인 경계 대칭 스펙트럼, $M - \mu \ll \mu - m$인 우측 절단 대칭 스펙트럼, 그리고 $\varepsilon$가 $\mu - m$에 가까운 강비대칭 준대칭 스펙트럼.
- **실패 위험**:
  - **$\varepsilon$-준대칭에서 $\varepsilon \to \mu - m$ 붕괴**: $\varepsilon$가 커져 $\mu - \varepsilon \to m$이 되면 중점 항 $G_{\mathrm{mid}}$의 하한 보호 효과가 사라지고 일반 $B_v$보다 느슨해질 수 있다. 이를 피하기 위해 정리 진술에 유효 영역($\varepsilon \ll \mu - m$)을 명시하고, 실용 경계로는 `D2_A`와의 최소값 포락선을 함께 제시한다.
  - **수치 정밀도 ($R \to \mu^-$)**: $1 - R^2/\mu^2$ 계산 시 $R \approx \mu$이면 유효숫자 손실이 발생하므로, 구현에서는 반드시 $\frac{(\mu - R)(\mu + R)}{\mu^2}$ 인수분해 형태와 `log1p`를 사용해 정밀도를 보전한다.

---

### 후보 3

- **id**: `D2_C`
- **title**: 랭크-$r$ 특이 이상치 분리를 통한 구간 이동 Hermite 쌍대 2차 모멘트 상계 정리
- **정리 진술 및 가정**:
  - **가정**: $n \ge 2$인 SPD 행렬 $A$의 고유값이 $\lambda_1 \le \dots \le \lambda_n \in [m, M]$ ($0 < m < m_{\mathrm{bulk}} < M$)에 놓이고, 최대 $r$개 ($1 \le r \le n - 1$)의 이상치 고유값만 벌크 하한 $m_{\mathrm{bulk}}$ 아래에 있다고 하자(즉, $\lambda_{r+1} \ge m_{\mathrm{bulk}}$; 예를 들어 $r=1$이면 두 번째 최소 고유값인 Fiedler 값 등의 하한 $\lambda_2 \ge m_2$가 알려진 경우). 평균 $\mu$와 분산 $v > 0$에 대해 $\alpha := r/n$, $p := \frac{v}{(\mu - m)^2 + v}$라 하자.
  - **진술**:
    1. **비활성 영역 ($\alpha \ge p$)**: 이상치 상한 $r$이 비활성이므로 $G(A) \le B_{n,v}^{\mathrm{exact}} \le B_v$가 그대로 성립한다.
    2. **활성 영역 ($\alpha < p$)**: 잔여 평균과 분산을
       $$\mu_{\mathrm{rem}} := \frac{\mu - \alpha m}{1 - \alpha}, \qquad v_{\mathrm{rem}} := \frac{(\mu - m)^2 + v}{(1 - \alpha)^2}(p - \alpha)$$
       로 정의하면 $\mu_{\mathrm{rem}} > m_{\mathrm{bulk}}$과 $v_{\mathrm{rem}} > 0$이 항상 자동 성립한다. $b_* := \mu_{\mathrm{rem}} + \frac{v_{\mathrm{rem}}}{\mu_{\mathrm{rem}} - m_{\mathrm{bulk}}} > m_{\mathrm{bulk}}$, $\tilde{p}_2 := \frac{v_{\mathrm{rem}}}{(\mu_{\mathrm{rem}} - m_{\mathrm{bulk}})^2 + v_{\mathrm{rem}}} \in (0, 1)$에 대해
       $$G(A) \le B_{r, m_{\mathrm{bulk}}, v} := \log\mu - \frac{r}{n}\log m - \left(1 - \frac{r}{n}\right)\Big(\tilde{p}_2 \log m_{\mathrm{bulk}} + (1 - \tilde{p}_2)\log b_*\Big) < B_v(\mu, v, m)$$
       가 상한 $M$의 크기와 무관하게 성립한다.
    3. **등호 조건**: $\lambda_1 = \dots = \lambda_r = m$이고 나머지 $n - r$개 고유값이 $\{m_{\mathrm{bulk}}, b_*\}$에만 놓일 때($(n-r)\tilde{p}_2 \in \mathbb{Z}$, $b_* \le M$) 정확히 등호가 성립한다.
    4. **특이 극한 ($m \to 0^+$) 붕괴 해소**: $r = O(1)$개의 소수 이상치만 $m \to 0^+$로 접근하고 벌크가 $m_{\mathrm{bulk}} > 0$ 이상에 머물 때, 기존 $B_v$는 $p\log(1/m)$으로 차원 $n$과 무관하게 발산하는 반면 본 경계는 $\frac{r}{n}\log(\mu/m) + O(1)$로 실제 특이 차수와 정확히 일치한다. 특히 $\lambda_1 = \dots = \lambda_r = m \to 0^+$이면 $B_{r, m_{\mathrm{bulk}}, v} / G(A) \to 1$로 점근 최적이 되며, 고정 $m$에서 $n \to \infty$이면 특이 항이 소멸해 벌크 경계로 수렴한다.
  - **일반성과 현실적 의미**: 문헌 조사 행 7에서 드러난 $B_v$의 가장 치명적인 현실 실패 모드는 소수의 근특이 이상치($\lambda_1 \ll \lambda_2$)가 존재할 때 $B_v$가 전체 고유값의 $p$ 비율이 모두 $m$에 몰려 있다고 가정해 $\log(1/m)$ 배 과대평가하는 현상이다. 스파이크 공분산 행렬, Krylov/Lanczos 수축(deflation) 전처리, 연결 그래프 라플라시안(Fiedler 값 하한 $\lambda_2 \ge m_2$) 등에서는 소수 극단 고유값 개수 $r$과 벌크 하한 $m_{\mathrm{bulk}}$가 자연스럽게 주어지므로, 차원이 커질수록 특이 이상치로 인한 경계 붕괴를 완전히 차단한다.
- **mechanism**:
  - **제어이론 / 준무한 최적화의 구간별 이동 쌍대 인증서 (Shifted Hermite Dual Certificate)**: 벌크 기준점 $m_{\mathrm{bulk}}$와 내부 접점 $b_*$에서 $\log x$에 접하는 2차 Hermite 다항식 $H(x; m_{\mathrm{bulk}}, b_*)$를 구성하면, 오차 함수 $\Delta(x) := \log x - H(x)$는 $\Delta'''(x) = 2/x^3 > 0$이므로 도함수 $\Delta'$가 엄밀 볼록이다. Rolle 정리로 $\Delta'(x_0) = \Delta'(b_*) = 0$인 $x_0 \in (m_{\mathrm{bulk}}, b_*)$가 유일하므로 $\Delta$는 $[m_{\mathrm{bulk}}, \infty)$에서 $\Delta(x) \ge 0$이고 $[m, m_{\mathrm{bulk}}]$에서 엄밀 증가하여 전역 최솟값이 정확히 $x = m$에서 발생한다. 따라서 벌크 $n - r$개 항에는 $\Delta(\lambda_i) \ge 0$, 이상치 $r$개 항에는 $\Delta(\lambda_i) \ge \Delta(m) = \log m - H(m)$을 적용한 뒤 평균하면, 2차 다항식 기댓값 $\mathbb{E}[H(X)]$ 안의 $\alpha H(m)$ 항이 정확히 소거되어 폐형식 3점 경계가 즉시 닫힌다.
- **Known Approaches와의 차이**:
  - Bai-Golub(1997)과 Sao(2026)의 Gauss-Radau / Gauss-Lobatto 구적법은 모든 고유값이 단일 지지 구간 $[m, M]$을 공유하는 것으로 취급하며, 3점 경계를 얻으려면 계산 비용이 큰 3차 모멘트 $\operatorname{tr}(A^3)$가 필요하다.
  - 본 정리는 3차 모멘트 없이 2차 모멘트 $(\mu, v)$만 유지하면서 다중 임계값(이상치 개수 제약 $\lambda_{r+1} \ge m_{\mathrm{bulk}}$)에 맞춰 단일 Hermite 다항식을 구간별로 평행이동하는 새로운 쌍대 인증 구조를 사용한다.
- **pilot_setup**:
  - $n \in \{8, 16, 32, 64\}$, $r \in \{1, 2, \lfloor n/8 \rfloor\}$, 벌크 $[m_{\mathrm{bulk}}, M] = [0.5, 5.0]$, 이상치 하한 $m \in \{10^{-1}, 10^{-3}, 10^{-6}, 10^{-9}\}$로 스파이크 스펙트럼을 구성한다.
  - 4대 범주(`extreme`: $r$개 이상치가 $m$에 고정되고 벌크가 2점에 집중, `singular`: $m \to 0^+$ 고정 벌크 극한 및 $\alpha \to p^-$ 경계, `equality`: 이론 3점 극값 스펙트럼 $(m^r, m_{\mathrm{bulk}}^{n_2}, b_*^{n_3})$, `typical`: Marchenko-Pastur 유사 벌크 + 소수 소이상치)에서 반례 0건, $B_{r, m_{\mathrm{bulk}}, v} / B_v$ 단축 배수, 그리고 $n$ 배증에 따른 $B_{r, m_{\mathrm{bulk}}, v} / G(A)$의 안정 유계성을 점검한다.
- **kill_if**:
  - $\lambda_{r+1} \ge m_{\mathrm{bulk}}$를 만족하는 스펙트럼에서 $G(A) > B_{r, m_{\mathrm{bulk}}, v} + 10^{-11}$인 반례가 1건이라도 나오거나, $m = 10^{-6}$, $r = 1$, $n = 64$ 스파이크 대조군에서 $B_{r, m_{\mathrm{bulk}}, v}$가 $B_v$ 대비 유의미한(2배 이상) 개선을 못 보이면 즉시 폐기한다.
  - **핵심 반증 대조군**: $\lambda_1, \dots, \lambda_r$가 $m$이 아닌 $(m, m_{\mathrm{bulk}})$ 내부에 놓이고 벌크에 큰 분산이 있는 스펙트럼(이동 쌍대 부등식의 내부 타당성 직접 검증) 및 $\alpha = p - 10^{-8}$ 근방 스펙트럼.
- **실패 위험**:
  - **경계 $\alpha \to p^-$에서의 수치 불안정**: $\alpha$가 $p$에 매우 가까우면 $v_{\mathrm{rem}} \to 0^+$가 되어 $b_* \to \mu_{\mathrm{rem}}$이 되지만, $\mu_{\mathrm{rem}} - m_{\mathrm{bulk}}$가 동시에 작아질 수 있다(특히 스펙트럼이 $(m^r, m_{\mathrm{bulk}}^{n-r})$에 근접할 때 $0/0$ 꼴 발생). 증명에서 해당 극한이 $\log\mu - \alpha\log m - (1-\alpha)\log m_{\mathrm{bulk}}$로 연속 수렴함을 보이고, 구현에서는 $v_{\mathrm{rem}} \le 10^{-15}(\mu_{\mathrm{rem}} - m_{\mathrm{bulk}})^2$일 때 $B_v$ 또는 직접 극한식으로 안전 분기한다.
  - **느슨한 $m$ 가정 함정**: 이상치가 실제로 $m_{\mathrm{bulk}}$ 근처에 있는데 $m \ll \lambda_1$을 느슨하게 주면 여전히 $\frac{r}{n}\log(1/m)$ 항이 남으므로, 검증 설계에서 타이트 $m = \lambda_1$ 케이스와 느슨한 $m < \lambda_1$ 케이스를 분리해 보고한다.

---

### 후보 4

- **id**: `D2_D`
- **title**: 가우시안 다중정보량(Hadamard 상관 백색화) 직교 분산 분해 2차 모멘트 상계 정리
- **정리 진술 및 가정**:
  - **가정**: $n \ge 2$인 $n \times n$ SPD 행렬 $A$가 고유값 범위 $[m, M]$ ($0 < m < M$), 대각 성분 $D := \operatorname{diag}(A_{11}, \dots, A_{nn})$ ($d_{\max} := \max_i A_{ii}$), 정규화 대각합 $\mu = \frac{1}{n}\operatorname{tr}(A)$, 고유값 분산 $v = \frac{1}{n}\|A\|_F^2 - \mu^2$를 갖는다고 하자. 상관 행렬 $C := D^{-1/2} A D^{-1/2}$의 비대각 제곱 상관계수 평균 $v_C := \frac{1}{n}\sum_{i \ne j} \frac{A_{ij}^2}{A_{ii} A_{jj}} = \frac{1}{n}\|C\|_F^2 - 1$과 알려진 상관 행렬 최소 고유값 하한 $m_C \in (0, \lambda_{\min}(C)]$ (별도 정보가 없으면 $m_C := m / d_{\max}$가 항상 유효)을 둔다.
  - **진술**:
    1. **정확 대각/상관 분산 및 갭 분해**:
       $$v = \underbrace{\frac{1}{n}\sum_{i=1}^n (A_{ii} - \mu)^2}_{v_{\mathrm{diag}}} + \underbrace{\frac{1}{n}\sum_{i \ne j} A_{ij}^2}_{v_{\mathrm{off}}}, \qquad G(A) = \underbrace{\left(\log\mu - \frac{1}{n}\sum_{i=1}^n \log A_{ii}\right)}_{G_{\mathrm{diag}}(A) \ge 0} + \underbrace{\left(-\frac{1}{n}\log\det C\right)}_{G(C) \ge 0}.$$
    2. **비점근 백색화 2차 모멘트 상계 및 포락선**:
       $$G(A) \le B_{\mathrm{corr}}(A) := G_{\mathrm{diag}}(A) + B_{n, v_C}^{\mathrm{exact}}\big(1,\, v_C,\, m_C\big),$$
       여기서 $B_{n, v_C}^{\mathrm{exact}}$는 후보 `D2_A`의 유한 차원 $n$ 2차 모멘트 상계(또는 연속 완화 $B_v(1, v_C, m_C)$)이다. 따라서 기저 불변 경계와의 최소 포락선
       $$G(A) \le B_{\mathrm{env}}(A) := \min\Big(B_{n,v}^{\mathrm{exact}}(\mu, v, m),\; B_{\mathrm{corr}}(A)\Big)$$
       이 모든 SPD 행렬 $A$에 대해 성립한다.
    3. **등호 조건 및 이분산 행렬에서의 엄밀 개선**:
       - 임의의 대각 SPD 행렬($v_C = 0$)에서는 고유값 분포나 분산 $v = v_{\mathrm{diag}}$의 크기와 무관하게 $B_{\mathrm{corr}}(A) = G_{\mathrm{diag}}(A) = G(A)$로 **정확 등호**가 성립한다(모든 순수 스펙트럼 모멘트 경계 $B_\mu, B_v, B_{n,v}^{\mathrm{exact}}$는 이 경우 엄밀히 느슨하다).
       - 모든 대각 성분이 동일한 행렬($A_{ii} \equiv \mu$)에서는 $m_C = m/\mu$, $v_C = v/\mu^2$가 되어 $B_{\mathrm{corr}}(A) = B_{n,v}^{\mathrm{exact}}(\mu, v, m)$으로 손실 없이 환원된다.
       - 일반적으로 $C$의 고유값이 `D2_A`의 극값 스펙트럼과 일치하고 $m_C = \lambda_{\min}(C)$일 때 등호가 성립한다.
  - **일반성과 현실적 의미**: 실제 응용(공분산 행렬, 커널 행렬, 전처리 시스템의 헤시안)에서 행렬 $A$는 고유값이 아닌 원소 형태로 주어지며, 변수 간 스케일 차이(이분산 대각 성분)가 크고 비대각 상관은 희소하거나 감쇠하는 경우가 흔하다. $G_{\mathrm{diag}}(A)$와 $v_C$는 고유값 분해 없이 $O(n)$과 $O(n^2)$ 연산만으로 직접 계산할 수 있어, 순수 스펙트럼 2차 모멘트 경계의 정보 한계를 돌파한다.
- **mechanism**:
  - **정보이론 다변량 가우시안 다중정보량(Total Correlation) 전이**: 공분산 $A$를 갖는 가우시안 벡터 $X \sim \mathcal{N}(0, A)$의 주변 엔트로피 합과 결합 엔트로피 차이는 다중정보량 $I(X_1;\dots;X_n) = \frac{1}{2}(\sum \log A_{ii} - \log\det A) = \frac{n}{2} G(C)$이다. Hadamard 부등식으로 로그행렬식 Jensen gap을 주변 분산 이질성 $G_{\mathrm{diag}}(A)$와 좌표당 다중정보량 $G(C)$로 정확히 분리한 뒤, $C$가 $\operatorname{tr}(C)/n = 1$, $v(C) = v_C$, 그리고 Rayleigh 몫 $x^T C x = (D^{-1/2}x)^T A (D^{-1/2}x) \ge m\|D^{-1/2}x\|_2^2 \ge m/d_{\max}$로 하계가 보장됨을 이용해 잔여 상관 항 $G(C)$에만 2차 모멘트 상계를 적용한다.
- **Known Approaches와의 차이**:
  - 조사된 모든 기존 기법(Specht, Lah-Ribarič, Bai-Golub, Denuit 외, Liao-Berg, Rodin, Sao)은 행렬의 직교 불변 스펙트럼 정보만 취급하므로 대각 분산 $v_{\mathrm{diag}}$와 비대각 결합 에너지 $v_{\mathrm{off}}$를 구분하지 못한다.
  - 본 접근은 정보이론의 다중정보량 분해와 Schur-Horn 대각/비대각 직교 분해를 결합해, 대각 이질성으로 인한 갭을 근사 없이 $O(n)$으로 제거하고 순수 상관 갭만 2차 모멘트로 상계한다.
- **pilot_setup**:
  - $n \in \{8, 16, 32, 64\}$의 실제 SPD 행렬 $A$를 직접 생성한다(대각 행렬, 지수 감쇠/대역 상관 + 이분산 대각 공분산 행렬, 무작위 직교 회전 $Q\Lambda Q^T$ 행렬, 강상관 특이 근접 행렬).
  - 4대 범주(`extreme`: 강이분산 대각 + 약상관 / 강상관, `singular`: $m \to 0^+$ 및 $d_{\max}/d_{\min} \to \infty$, `equality`: 임의 대각 행렬 및 등대각 극값 행렬, `typical`: Wishart / 지수 커널 공분산 행렬)에서 $B_{\mathrm{corr}}(A)$와 $B_{\mathrm{env}}(A)$의 반례 0건, $B_v$ 대비 개선율, $n$ 배증 시 비율 유계성을 검증한다.
- **kill_if**:
  - 임의의 SPD 행렬 $A$에서 $G(A) > B_{\mathrm{corr}}(A) + 10^{-11}$인 반례가 1건이라도 발견되거나, 현실적 공분산 대조군(이분산 대역/커널 행렬)에서 $B_{\mathrm{corr}}(A)$가 $m_C = m/d_{\max}$의 느슨함 때문에 $B_v$보다 거의 항상 열등하게 나오면 폐기한다.
  - **핵심 반증 대조군**: 대각 스케일 비 $d_{\max}/d_{\min} \ge 10^3$이면서 비대각 상관계수가 큰($\rho_{ij} \approx 0.8$) 강결합 SPD 행렬($m_C = m/d_{\max}$의 최악 완화 시험).
- **실패 위험**:
  - **저장소 인터페이스 및 기저 의존성 한계**: `repo_scan`에 따르면 `src/spectrum_utils.py`는 1차원 고유값 배열만 입력받으며, 본 정리는 고유값뿐 아니라 행렬 $A$ 자체(대각 성분과 $v_C$)를 요구하는 기저 의존 정리이다. 연구 계획서의 순수 스펙트럼 틀에 엄격히 맞춰야 한다면 `D2_A`, `D2_B`, `D2_C`가 우선이고, 행렬 원소 활용이 허용되는 확장 트랙에서 본 정리가 가장 큰 실용 개선을 낸다.
  - **거친 하한 $m_C = m/d_{\max}$에 의한 역전 위험**: $d_{\max} \gg \mu$이고 상관이 매우 강한 행렬에서는 $m_C = m/d_{\max} < m/\mu$가 되어 $B_{\mathrm{corr}}(A)$ 단독으로는 $B_{n,v}^{\mathrm{exact}}$보다 느슨해질 수 있다. 이를 방지하기 위해 정리 2항에서 기저 불변 경계와의 최소 포락선 $B_{\mathrm{env}}(A)$를 명시적으로 결합해 어떤 행렬에서도 기존 경계보다 나빠지지 않도록 보장한다.
