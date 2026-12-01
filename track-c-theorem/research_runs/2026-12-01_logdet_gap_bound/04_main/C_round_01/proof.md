## 요약

이 정리는 고윳값이 모두 m 이상(위로는 M 이하)인 n×n SPD 행렬에서, 평균 mu와 분산 v가 주어졌을 때 로그행렬식 Jensen gap의 정확한 최댓값을 유한한 n에서 닫힌 형태로 준다. 최댓값을 만드는 스펙트럼은 하나뿐이다. m이 n-1-j개, 중간값 a가 1개, 큰 값 b가 j개다.

`G(A) <= B_n = log(mu) - [ (n-1-j) log m + log a + j log b ] / n,  j = floor( n (mu-m)^2 / ((mu-m)^2 + v) )`

이 값은 M에 의존하지 않는다. 문제가 실현 가능하면 b <= M은 저절로 성립한다. 기존의 연속 분포 상계 B_v와의 차이는 다음과 같다.

`0 <= B_v - B_n <= (log(b_inf/m) - 1 + m/b_inf) / n`

이 차이는 n(1-p)가 정수일 때만 0이다. n이 커질 때의 선도항 계수도 닫힌 형태로 구했다.

증명의 핵심: 합과 제곱합을 고정한 채 세 좌표를 3차 다항식의 근으로 보고, 상수항을 조금 바꾸면 곱이 엄격히 줄어든다. 이 조작으로 극값이 아닌 배치를 모두 배제하고, 남은 형태는 2차 방정식으로 유일하게 정한다. 같은 논법을 위쪽 끝 M에 거꾸로 적용하면 정확한 하계도 얻는다.

## 이전 반박 대응

첫 라운드라 해당 사항이 없다.

---

## 1. 기호와 정리

$A$는 $n\times n$ SPD 행렬이고($n\ge 2$), 고윳값은 $\lambda_1,\dots,\lambda_n$이다.
$\mu=\frac1n\sum\lambda_i$, $v=\frac1n\sum(\lambda_i-\mu)^2$로 두고, Jensen gap(산술평균의 로그와 로그의 산술평균 사이의 차)을 다음과 같이 쓴다.
$$G(A)=\log\mu-\tfrac1n\log\det A=\log\mu-\tfrac1n\sum_i\log\lambda_i .$$
$0<m<M$에 대해 실현 가능 집합은 $\mathcal F=\mathcal F(n,m,M,\mu,v)=\{\lambda\in[m,M]^n:\ \text{평균 }\mu,\ \text{분산 }v\}$이다.

**가정.** $v>0$이고 $\mathcal F\neq\emptyset$이다. 이때 $m<\mu<M$이 저절로 성립한다. $v=0$이면 $G=0$이므로 다룰 것이 없다.

**보조량.**
$$d=\mu-m,\quad s=v+d^2,\quad p=\frac{v}{s},\quad q=n(1-p)=\frac{nd^2}{s},\quad c=\frac sd,\quad b_\infty=m+c=\mu+\frac{v}{\mu-m},$$
$$j=\lfloor q\rfloor,\quad k=n-1-j,\quad \theta=q-j\in[0,1),\quad \Delta=\sqrt{\,j\,n\,(j+1-q)\,s\,},$$
$$a=m+\frac{nd-\Delta}{j+1},\qquad b=m+\frac{jnd+\Delta}{j(j+1)} .$$
수치적으로 안정한 같은 식은 $\alpha:=a-m=\dfrac{c\,q\,\theta}{q+\sqrt{jq(1-\theta)}}$, $\beta:=b-m=\dfrac{qc-\alpha}{j}$이다.

### 정리 1 (유한 n 정확 양측 경계)

(i) **실현 가능성.** $\mathcal F\neq\emptyset$일 필요충분조건은 $q\ge1$이고 $b\le M$인 것이다. 이때 $1\le j\le n-1$이고 $m\le a\le b\le M$이다.

(ii) **정확 상계.** 모든 $\lambda\in\mathcal F$에 대해
$$G(\lambda)\ \le\ B_n:=\log\mu-\frac1n\Big[k\log m+\log a+j\log b\Big].$$
등호는 고윳값 다중집합이 $\{m^{(k)},\,a,\,b^{(j)}\}$일 때, 그리고 그때만 성립한다. 지수 $(k)$는 중복 개수다. 예를 들어 그 대각행렬이 등호를 만든다. 따라서 $B_n=\max_{\mathcal F}G$이다.

(iii) **M 무관성.** $B_n$과 그 극값 스펙트럼은 $M$에 의존하지 않는다. 즉 하한 $m$만 둔 문제의 최댓값과 상자 $[m,M]$ 문제의 최댓값이 같다.

(iv) **정확 하계.** 위쪽 끝에서 같은 양을 정의한다. $d'=M-\mu$, $s'=v+d'^2$, $q'=nd'^2/s'$, $j'=\lfloor q'\rfloor$, $k'=n-1-j'$, $\Delta'=\sqrt{j'n(j'+1-q')s'}$로 두고
$$a'=M-\frac{nd'-\Delta'}{j'+1},\qquad b'=M-\frac{j'nd'+\Delta'}{j'(j'+1)}$$
이라 하자. 그러면 $m\le b'\le a'\le M$이고, 모든 $\lambda\in\mathcal F$에 대해
$$G(\lambda)\ \ge\ B_n^{\rm low}:=\log\mu-\frac1n\Big[k'\log M+\log a'+j'\log b'\Big].$$
등호는 다중집합이 $\{(b')^{(j')},a',M^{(k')}\}$일 때만 성립한다.

### 정리 2 (연속 상계 B_v와의 비교, 양자화 격차)

$B_v=\log\mu-p\log m-(1-p)\log b_\infty$는 Known Results의 Bai-Golub(1997), Denuit-Lefèvre-Shaked(1998) 상계다. $u=1-m/b_\infty\in(0,1)$, $\varphi(x)=-\log(1-x)-x$로 두자.

(i) **정확 항등식.** $g(y)=\log(m+c)+\frac{y-c}{m+c}-\log(m+y)\ \ (\ge0)$이라 하면
$$n(B_v-B_n)=(1-\theta)\,g(0)-g(\alpha)-j\,g(\beta),\qquad g(0)=\varphi(u).$$

(ii) **양쪽 추정.**
$$0\le B_v-B_n\le\frac{(1-\theta)\varphi(u)}{n}\le\frac{\log(b_\infty/m)-1+m/b_\infty}{n}.$$
첫 부등식이 등호인 것은 $q\in\mathbb Z$(즉 $np\in\mathbb Z$)일 때, 그리고 그때만이다.

(iii) **선도항.** $(m,\mu,v)$를 고정하고 $n\to\infty$로 보내면, $\theta_n=\{n(1-p)\}$에 대해
$$B_v-B_n=\frac{L(\theta_n)}{n}+R_n,\qquad L(\theta)=(1-\theta)\varphi(u)-\varphi\big(\sqrt{1-\theta}\,u\big)=\sum_{r\ge3}(1-\theta)\big(1-(1-\theta)^{\frac{r-2}{2}}\big)\frac{u^r}{r}.$$
나머지는 $|R_n|\le \frac{3}{2}\big(\frac{c}{m}\big)^2\frac{1}{nj}=O(1/n^2)$을 만족한다. $L(0)=0$이고 $L(1^-)=0$이며, $\theta\in(0,1)$에서는 $L(\theta)>0$이다.

(iv) **사슬.** $B_n\le B_v\le B_\mu\le\log S(M/m)$이다. 첫 부등식이 엄격하면 trace를 쓰지 않는 Specht 상계보다 엄격히 작다.

### 명제 3 (비율 유계성과 비율 최적성)

$h(x;\mu)=\dfrac{\mu\log(\mu/x)+x-\mu}{\mu(x-\mu)^2}$로 두자(Liao-Berg 2019). 모든 $\lambda\in\mathcal F$에 대해
$$1\ \le\ \frac{B_n}{G(\lambda)}\ \le\ \frac{h(m;\mu)}{h(M;\mu)}\ \le\ \Big(\frac Mm\Big)^2 .$$
이 상한은 $n$에 의존하지 않는다. 또 $(n,m,M,\mu,v)$만의 함수인 어떤 유효 상계 $U$도 $U\ge B_n$이므로, 모든 $\lambda$에서 $U/G(\lambda)\ge B_n/G(\lambda)$이다.

---

## 2. 증명

### 보조정리 1 (곱 감소 이동)

$m<x\le y<z\le M$이면 충분히 작은 $\delta>0$마다 다음을 만족하는 $x',y',z'$가 있다.
- $x'+y'+z'=x+y+z$
- $x'^2+y'^2+z'^2=x^2+y^2+z^2$
- $x'y'z'=xyz-\delta$
- $m<x'<y'<z'<z$

*증명.* $p(t)=(t-x)(t-y)(t-z)$로 두고 $p_\delta=p+\delta$라 하자. 두 다항식의 $t^2$ 계수와 $t$ 계수는 같고 상수항만 $\delta$만큼 다르다.

$0<\varepsilon<\min\{x-m,\ (z-y)/2\}$를 고르되, $x<y$이면 $\varepsilon<(y-x)/2$도 만족하게 한다. 부호를 살피면 $p(x-\varepsilon)<0$, $p(y+\varepsilon)<0$, $p(z-\varepsilon)<0$이다. 경우 $x<y<z$에서는 세 인수의 부호를 직접 보면 된다. 경우 $x=y<z$에서는 $p(x\pm\varepsilon)=\varepsilon^2(x\pm\varepsilon-z)<0$이고 $p(z-\varepsilon)=-\varepsilon(z-\varepsilon-x)^2<0$이다.

한편 $p_\delta(x)=p_\delta(y)=p_\delta(z)=\delta>0$이다. 따라서 $\delta<\min\{|p(x-\varepsilon)|,|p(y+\varepsilon)|,|p(z-\varepsilon)|\}$이면 중간값 정리에 의해 근 $x'\in(x-\varepsilon,x)$, $y'\in(y,y+\varepsilon)$, $z'\in(z-\varepsilon,z)$가 있다. 세 구간은 서로 겹치지 않으므로 이것이 $p_\delta$의 세 근 전부이고, $p_\delta=(t-x')(t-y')(t-z')$이다.

근과 계수의 관계(Vieta)에 의해 $e_1$과 $e_2$가 보존되므로 합과 제곱합($=e_1^2-2e_2$)도 보존되고, 곱은 $e_3-\delta$가 된다. 범위는 $x'>x-\varepsilon>m$, $z'<z\le M$이다. ∎

### 보조정리 1′ (곱 증가 이동, 거울상)

$m\le x<y\le z<M$이면 합과 제곱합을 보존하면서 곱을 $\delta$만큼 늘리고 $x<x'<y'<z'<M$을 만족하는 이동이 있다.

*증명.* $p-\delta$에 대해 위와 같은 부호 논증을 하면 근이 $(x,x+\varepsilon)$, $(y-\varepsilon,y)$, $(z,z+\varepsilon)$에 있다. $y=z$인 경우에는 $p(y\pm\varepsilon)=\varepsilon^2(y\pm\varepsilon-x)>0$을 쓴다. ∎

### 보조정리 2 (형태의 유일성)

$n,d>0,s>0$이 주어졌을 때, 정수 $j\ge1$, $k=n-1-j\ge0$과 $0\le\alpha\le\beta$로 이루어진 다중집합 $\{0^{(k)},\alpha,\beta^{(j)}\}$가 평균 $d$, 2차 적률 $s$를 가질 필요충분조건은 $q=nd^2/s\in[1,n)$이고 $j\in[q-1,q]$이며 $\alpha,\beta$가 §1의 식으로 주어지는 것이다. 이 다중집합은 유일하다.

*증명.* 조건은 $\alpha+j\beta=nd$와 $\alpha^2+j\beta^2=ns$다. $\alpha$를 소거하면
$$j(j+1)\beta^2-2ndj\beta+n^2d^2-ns=0$$
이고, 판별식/4는 $jn\big((j+1)s-nd^2\big)=jn(j+1-q)s$이다. 따라서 실근이 있으려면 $j+1\ge q$여야 한다.

$\alpha\le\beta$는 $\beta\ge nd/(j+1)$과 동치다. 이 값이 꼭짓점이므로 $\beta$는 큰 근 $\beta=\frac{jnd+\Delta}{j(j+1)}$이고, $\alpha=nd-j\beta=\frac{nd-\Delta}{j+1}$이다.

$\alpha\ge0$은 $n^2d^2\ge jn((j+1)s-nd^2)$, 곧 $nd^2(j+1)\ge j(j+1)s$, 곧 $j\le q$와 동치다.

$q\notin\mathbb Z$이면 $j=\lfloor q\rfloor$ 하나뿐이다. $q\in\mathbb Z$이면 $j=q-1$일 때 $\Delta=0$, $\alpha=\beta=nd/q$이고, $j=q$일 때 $\alpha=0$, $\beta=nd/q$이다. 두 경우 모두 다중집합 $\{0^{(n-q)},(nd/q)^{(q)}\}$로 같다.

$q<n$은 $v>0$에서 나온다. $q\ge1$은 다음에서 나온다. 음이 아닌 $x_i$에 대해 $\sum x_i^2\le(\sum x_i)^2$이므로 $ns\le n^2d^2$이고, 따라서 실현 가능하면 항상 $q\ge1$이다. 다중집합을 $\alpha$를 위쪽 그룹으로 옮겨 $j=0$인 표현으로 바꾸어도 $q=1$인 같은 다중집합만 나온다. 이로써 $j\ge1$로 정규화할 수 있다. ∎

### 정리 1의 증명

$\mathcal F$는 공집합이 아닌 콤팩트 집합이고 $\sum\log\lambda_i$는 그 위에서 연속($\lambda_i\ge m>0$)이므로 최솟점 $\lambda^*$가 있다. $\mu$가 고정되어 있으므로 $G$의 최댓점은 곱 $\prod\lambda_i$의 최솟점과 같다.

$E=\{i:\lambda^*_i>m\}$로 두고, $i_1\in E$를 $E$ 안에서 값이 가장 작은 첨자 하나라 하자.

**주장: $E\setminus\{i_1\}$의 값은 모두 같다.** 그렇지 않다면 $i_2,i_3\in E\setminus\{i_1\}$에서 $\lambda^*_{i_2}<\lambda^*_{i_3}$이다. $x=\lambda^*_{i_1}\le y=\lambda^*_{i_2}<z=\lambda^*_{i_3}$이고 $x>m$이므로 보조정리 1을 쓸 수 있다. 세 좌표를 바꾸면 평균, 분산, 상자 제약이 유지된 채 곱이 엄격히 줄어들어 최소성에 모순이다.

$v>0$이므로 $E\ne\emptyset$이다. 따라서 $\lambda^*-m$은 $\{0^{(k)},\alpha,\beta^{(j)}\}$ 꼴이다($j\ge1$, $0\le\alpha\le\beta$). $|E|=1$이면 $\alpha=0$, $j=1$로 쓴다. 보조정리 2에 의해 이 다중집합은 §1의 식과 같고, 이것이 (ii)의 상계와 등호 조건이다. 최댓점이라면 반드시 이 꼴이어야 하고 그 꼴은 하나뿐이기 때문이다.

(i): $\mathcal F\ne\emptyset$이면 최솟점은 $\mathcal F$에 속하고 §1의 다중집합과 같으므로 $b\le M$이고 $q\ge1$이다. 거꾸로 $q\ge1$이고 $b\le M$이면 $\{m^{(k)},a,b^{(j)}\}\subset[m,M]$이 평균 $\mu$, 분산 $v$를 가지므로 $\mathcal F\ne\emptyset$이다.

(iii): 보조정리 1의 이동은 위쪽 제약을 쓰지 않고($z'<z$), 식에도 $M$이 나타나지 않는다.

(iv): 곱의 최댓점을 생각한다. $E'=\{i:\lambda_i<M\}$에서 값이 가장 큰 첨자 하나를 $i_1$이라 하자. 나머지 두 첨자의 값이 $x<y$이면 $x<y\le z=\lambda_{i_1}<M$이므로 보조정리 1′로 곱을 키울 수 있어 모순이다. 따라서 $M-\lambda$는 $\{0^{(k')},\alpha',\beta'^{(j')}\}$ 꼴이다. 평균은 $d'$이고 2차 적률은 $\frac1n\sum(M-\lambda_i)^2=v+d'^2=s'$이다. 그 뒤는 보조정리 2와 같다. $b'\ge m$은 (i)와 같은 논리로 자동이다. ∎

### 정리 2의 증명

$\psi(y)=\log(m+y)$로 두고, $T$를 $y=c$에서 $\psi$에 접하는 직선이라 하면 $g=T-\psi\ge0$이다($\psi$가 오목이기 때문).

$k-np=\theta-1$, $q=j+\theta$, $j\beta=jc+\theta c-\alpha$를 쓰면
$$n(B_v-B_n)=(\theta-1)\psi(0)+\psi(\alpha)+j\psi(\beta)-(j+\theta)\psi(c).$$
$\psi=T-g$를 대입하고 $T$가 선형임을 쓰면 $j[T(\beta)-T(c)]=T'(c)(\theta c-\alpha)$이고, 정리하면 (i)이 나온다.
$$g(0)=\log\tfrac{b_\infty}{m}-\tfrac{c}{b_\infty}=\varphi(u),\qquad g(c(1-r))=\varphi(ru).$$

(ii): $g\ge0$이므로 $n(B_v-B_n)\le(1-\theta)\varphi(u)$이다. 하한 $B_n\le B_v$는 $B_v$가 $[m,\infty)$ 위의 모든 분포에 대해 성립하는 상계라는 데서 나온다(Known Results, Bai-Golub). 등호 조건은 다음과 같다. $H$를 $m$에서 $\log$와 값이 같고 $b_\infty$에서 값과 미분이 같은 2차 Hermite 보간이라 하면
$$\log x-H(x)=\frac{(\log)'''(\xi)}{6}(x-m)(x-b_\infty)^2,\qquad (\log)'''=\frac{2}{\xi^3}>0.$$
이 식은 Rolle 정리를 거듭 써서 얻는다. 따라서 $x\ge m$에서 $\log x\ge H(x)$이고, 등호는 $x\in\{m,b_\infty\}$일 때만이다. $B_n=B_v$이면 극값 스펙트럼이 $\{m,b_\infty\}$ 위에만 있어야 하고, $m$의 개수가 $np$이므로 $np\in\mathbb Z$이다. 거꾸로 $q\in\mathbb Z$이면 보조정리 2에서 $\alpha=0$, $\beta=nd/q=c$이므로 $B_n=B_v$이다. $\varphi(u)<\log(b_\infty/m)$은 $u>0$에서 자명하다.

(iii): $r=\sqrt{1-\theta}$, $\alpha_\infty=c(1-r)$로 두면 $L=(1-\theta)g(0)-g(\alpha_\infty)=r^2\varphi(u)-\varphi(ru)$이다. 급수 $\varphi(x)=\sum_{r'\ge2}x^{r'}/r'$에서 $r'=2$ 항이 소거되어 위의 양항 급수가 남는다. 따라서 $\theta\in(0,1)$에서 $L>0$이다.

나머지 항은 두 부분으로 나눈다.

첫째, $\alpha-\alpha_\infty$를 계산한다.
$$\alpha-\alpha_\infty=\frac{c}{j+1}\Big[\theta-1+r\,w\Big],\qquad w=\frac{2j+1-j\theta}{(j+1)+\sqrt{j^2+j\theta}}\in[0,1].$$
대괄호 안은 $[-1,\tfrac14]$에 있으므로 $|\alpha-\alpha_\infty|\le c/(j+1)$이다. 또 $\alpha\le nd/(j+1)=qc/(j+1)\le c$이고 $\alpha_\infty\le c$이며, $[0,c]$에서 $|g'|\le c/(m(m+c))$이다.

둘째, $g(c)=g'(c)=0$이고 $g''\le1/m^2$이며 $|\beta-c|=|\theta c-\alpha|/j\le c/j$이므로 $j\,g(\beta)\le c^2/(2m^2j)$이다.

둘을 합치면 $|n(B_v-B_n)-L(\theta_n)|\le\frac{3}{2}(c/m)^2/j$이다. 그리고 $j\ge n(1-p)-1$이다.

(iv): $B_v\le B_\mu$와 $B_\mu\le\log S(M/m)$은 Known Results에 있다. ∎

손으로 대조한 값(정리 2(iii)): $m=1$, $\lambda=(1,2,3,4)$이면 $j=2$에서 $n(B_v-B_n)=0.0660$이고 $L(\theta=4/7)=0.0613$이다. 두 값이 가깝다.

### 명제 3의 증명

$f=-\log$이면 $f'$이 오목이므로($f'''<0$) $h(\cdot;\mu)$는 감소한다(Liao-Berg 2019, Known Results). 등식 $G(\lambda)=\frac1n\sum h(\lambda_i;\mu)(\lambda_i-\mu)^2$에서 $\lambda_i\le M$이면 $G(\lambda)\ge h(M;\mu)v$이다.

극값 스펙트럼 $\lambda^*\in[m,M]^n$은 같은 $(\mu,v)$를 가지므로 $B_n=G(\lambda^*)\le h(m;\mu)v$이다. $h(x;\mu)$는 $\xi$가 $x$와 $\mu$ 사이에 있을 때 $f''(\xi)/2=1/(2\xi^2)$의 평균이므로 $h(m)\le1/(2m^2)$, $h(M)\ge1/(2M^2)$이다.

최적성: 유효 상계 $U$를 $\lambda^*$에 적용하면 $U\ge G(\lambda^*)=B_n$이다. ∎

---

## 3. 가정이 계획서의 질문을 덮는가

- 계획서의 설정 $(n,m,M,\mu,v)$, $0<m<M$, 임의의 $n\ge2$를 그대로 쓰고 범위를 좁히지 않았다. 추가로 쓴 가정은 $v>0$(자명한 경우를 제외)과 $\mathcal F\ne\emptyset$뿐이다. $\mathcal F\ne\emptyset$은 실제 행렬에서 계산한 $(\mu,v)$라면 항상 성립한다.
- $m$이 실제 최소 고윳값보다 느슨한 경우(singular 범주)도 덮는다. 상계는 이 경우에도 유효하다.
- Rodin(2017)의 영역 $q\ge n-1$에서는 $k=0$이 되고, $a=\mu-\sqrt{(n-1)v}$, $b=\mu+\sqrt{v/(n-1)}$이 되어 Rodin의 극값과 정확히 같다. 손으로 대입해 확인했다. 따라서 새로운 부분은 $q<n-1$, 곧 $\mu-\sqrt{(n-1)v}<m$인 영역 전체다. 선행연구 조사가 열린 문제로 지목한 영역이 바로 여기다.

## 4. 크기가 커질 때의 예측 (반증자가 대조할 것)

1. **equality 범주.** $\{m^{(k)},a,b^{(j)}\}$에서는 모든 $n$에서 $B_n/G=1$이다. 부동소수 오차 수준만 남는다.
2. **고정 상자의 typical 스펙트럼.** 모든 $n$에서 $1\le B_n/G\le h(m;\mu)/h(M;\mu)$이다. 예를 들어 $[1,10]$, $\mu\approx5.5$이면 손계산으로 이 상한은 약 4.02이다.
   - $[1,10]$ 균등 표본(양 끝 포함)이면 $n\to\infty$에서 $B_n/G\to B_v/G_{\rm pop}\approx0.2453/0.1463\approx1.68$로 수렴할 것으로 예측한다. 손계산이다.
   - $n=8$에서는 $B_n$이 $B_v$보다 최대 $(1-\theta)\cdot1.089/8$만큼 작으므로 비율이 이보다 다소 낮을 것이다.
   - 비율은 $n$을 두 배로 늘려도 커지지 않는다.
3. **같은 $(m,\mu,v)$에서 n을 두 배로 늘릴 때.** $B_n\approx B_v-L(\theta_n)/n$이다. 예: $m=1$, $\mu=2.5$, $v=1.25$.

   | n | 예측 $B_n$ |
   |---|---|
   | 8 | 0.1378 |
   | 16 | 0.1388 |
   | 32 | 0.1404 |
   | 64 | 0.1418 |
   | 극한 $B_v$ | 0.1423 |

   모두 손으로 계산한 근사다. $\theta_n$이 진동하므로 단조 증가는 보장되지 않는다. 포락선은 $1/n$으로 줄어든다.
4. **singular 범주.**
   - $m\to M$이면 $h(m)/h(M)\to1$이 되어 비율이 1로 수렴한다.
   - $\mu\to m$이면 $v\le(\mu-m)(M-\mu)\to0$이고 비율 상한은 유한한 값으로 수렴한다.
   - $m\to0^+$이면 상한 $h(m;\mu)/h(M;\mu)$가 $\log(1/m)$ 속도로 커진다. 이것은 피할 수 없다. 명제 3에 의해 같은 입력만 쓰는 어떤 유효 상계도 극값 스펙트럼을 실현 가능 원소로 가지므로, 같은 비율 이상을 보인다.
   - 고정된 스펙트럼에 느슨한 $m\to0$을 주면, $\mu^2\ge(n-1)v$일 때 $B_n$은 Rodin 값으로 수렴해 유계이고, 아니면 $(k/n)\log(1/m)$로 발산한다.
5. **하계.** 모든 경우에 $G\ge B_n^{\rm low}$이고, 등호는 $\{(b')^{(j')},a',M^{(k')}\}$일 때다.

## 5. 알려진 결과와의 관계

- $B_\mu$, $B_v$, Specht 상계, Liao-Berg 상하계, Rodin 정리는 다시 증명하지 않고 인용했다. 예외는 정리 2(ii)의 "등호 ⇒ $np\in\mathbb Z$" 방향인데, Known Results 표에는 반대 방향만 적혀 있어서 Hermite 오차식으로 보충했다.
- $B_v$와의 차이: $B_v$는 연속 분포에 대한 최적값이고, $np\notin\mathbb Z$이면 실제 $n\times n$ 행렬로는 도달할 수 없다. $B_n$은 유한 $n$에서 도달 가능한 정확한 최댓값이며, 양자화 격차의 크기와 선도 계수 $L(\theta)$를 닫힌 형태로 준다.
- Rodin과의 차이: Rodin의 결과는 하한 $m$이 활성이 아닌 영역에서만 최적이다. 이 정리는 모든 영역을 덮고, Rodin의 결과를 특수한 경우로 포함한다.
- 신규성에 대한 불확실성: 합과 제곱합을 고정한 대칭 최적화에서 "변수 대부분이 같아진다"는 구조 원리는 부등식 문헌(검색어 예: "equal variable method")에 이미 있을 가능성이 있다. 나는 확인하지 못했다. 감사 단계에서 이 계열 문헌에 상자 제약과 $\log$를 다룬 같은 결과가 있는지 확인해야 한다.

## 6. 반증자에게: 검증 한계와 계산 주의

- **나는 수치 검증을 하지 못했다.** 이 세션에서 Bash 실행이 거부되었다. 손으로 대조한 것은 다음 셋뿐이다.
  - $n=3$, $(1,2,3)$: 극값이 원래 스펙트럼과 같다.
  - $n=4$, $(1,1,1,5)$: 극값과 일치한다.
  - $n=4$, $(1,2,3,4)$: $a=1.8453$, $b=3.5774$(2개), 합 10과 제곱합 30이 보존되고, $B_n=0.12582$, $G=0.12178$, $B_v=0.14231$이다.

  §4의 수치도 모두 손계산 예측이다. SLSQP 대조와 네 범주 탐색은 반증자 실행에 맡긴다.
- 계산 시에는 $\alpha=cq\theta/(q+\sqrt{jq(1-\theta)})$를 쓰고, $B_n=-\frac1n[k\log(m/\mu)+\mathrm{log1p}((\alpha-d)/\mu)+j\,\mathrm{log1p}((\beta-d)/\mu)]$로 계산하기를 권한다. 큰 수끼리 빼는 데서 생기는 오차를 피하기 위해서다.
- $q$가 정수에 아주 가까우면 $\lfloor q\rfloor$가 반올림 오차로 흔들릴 수 있다. 보조정리 2에 의해 두 선택이 같은 다중집합을 주므로 $B_n$은 연속이다. 따라서 이 흔들림은 반례가 아니다.
- 반례 판정 기준: $G(\lambda)>B_n+10^{-11}$, $G<B_n^{\rm low}-10^{-11}$, 실현 가능한 입력에서 $b>M$ 또는 $b'<m$, 또는 $n$이 고정된 상자에서 $B_n/G>h(m;\mu)/h(M;\mu)$. 이 중 하나라도 나오면 정리가 틀린 것이다.
