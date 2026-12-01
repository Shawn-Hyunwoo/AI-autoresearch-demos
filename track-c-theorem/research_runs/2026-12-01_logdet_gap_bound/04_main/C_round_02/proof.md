## 요약

평균 mu, 분산 v를 알고 고윳값이 모두 [m, M] 안에 있는 n×n SPD 행렬에서, 로그행렬식 Jensen gap(평균의 로그와 로그의 평균의 차)이 가질 수 있는 정확한 최댓값과 최솟값을 유한한 n에서 닫힌 형태로 구했다. 최댓값을 만드는 스펙트럼은 하나뿐이고 모양이 정해져 있다. 값 m이 k개, 중간값 a가 1개, 큰 값 b가 j개다.

`G(A) <= B_n = log(mu) - [ k log m + log a + j log b ] / n,  j = floor( n (mu-m)^2 / ((mu-m)^2 + v) ),  k = n-1-j`

B_n은 정확한 최댓값이다. 그래서 같은 입력만 쓰는 어떤 상계도 B_n보다 작을 수 없다. n을 두 배로 늘리면 B_n은 커지면서 연속 분포 상계 B_v에 가까워진다. 그 차이는 1/n 이하로 줄어들고, 경계 대 실제값 비율은 n과 무관한 상수로 위가 막혀 있다.

증명의 핵심은 다음과 같다. 세 좌표를 3차 다항식의 근으로 보고 상수항만 조금 바꾸면 합과 제곱합은 그대로이고 곱만 엄격히 줄어든다. 이 조작으로 극값이 아닌 배치를 모두 배제하면 남는 모양은 2차 방정식 하나로 정해진다.

## 이전 반박 대응

1. **특이 극한의 유계 조건.** 지적이 맞다. 고정 스펙트럼에서 m을 0으로 보낼 때 q(m)은 극한값 q_0 = n mu^2/(mu^2+v)에 아래에서 엄격하게 다가간다. 그래서 q_0이 정수이면 j는 q_0 - 1에 머문다. 지난 라운드에서는 이 경계 경우를 잘못 판정했다. 명제 5에서 `B_n = (k_0/n) log(1/m) + O(1)`, `k_0 = n - ceil(q_0)`로 바로잡았다. 유계일 필요충분조건은 μ² > (n−1)v(엄격 부등호)다. (1,1,4)는 k_0 = 1인 경우에 해당한다. 이 발산은 같은 입력을 쓰는 모든 유효 상계에서 피할 수 없다는 것도 명제 3으로 함께 증명했다.

2. **차원 배증.** 지적 가운데 사실 부분, 곧 B_{2n} ≥ B_n이고 q가 정수가 아니면 엄격 부등식이라는 점은 맞다. 이를 명제 4로 정식화했다. 지난 라운드 §4.3의 "단조 증가는 보장되지 않는다"는 배증에 한해서는 틀린 말이었다. 같은 명제에서 비율의 증가가 유계라는 것도 보인다.
   - 복제 스펙트럼의 비율은 단조 증가하지만 B_v/G로 수렴한다.
   - 남은 증가분 전체는 `(1−θ)φ(u)/(n_0 G)` 이하다.
   - n과 무관한 상계 B_v도 비율이 상수 B_v/G다. 그런데 B_n의 비율은 모든 n에서 그 상수 이하다.
   - B_n은 정확한 최댓값이므로, 이 증가는 경계가 느슨해져서 생긴 것이 아니다. 실현 가능한 최악 gap 자체가 커진 것이다. 어떤 유효 상계도 이보다 작은 비율을 낼 수 없다.

   (1,2,3,4)를 복제한 경우의 손계산 비율은 n = 8, 16, 32, 64에서 1.1315, 1.1395, 1.1528, 1.1640이고 극한은 1.1686이다(§4). "비율이 커진다"는 것을 실패로 보려면 B_v보다 엄격히 강하면서 비율이 일정한 상계가 있어야 한다. 명제 3에 의해 그런 상계는 존재하지 않는다.

3. **실현 가능성 판정 순서와 Specht 비교.** 정리 1(i)을 다음 순서로 고쳐 적었다: m<μ<M을 확인하고, q≥1을 확인한 뒤, 그때만 b를 계산해 b≤M을 확인한다. Specht 상계보다 엄격히 작아질 필요충분조건도 정리 2(iv)에 정확히 적었다.

4. **비자명성.** 반박 측 판정(non_trivial: true)을 그대로 받아들인다. 선행 출판 여부의 불확실성은 §5에 그대로 둔다.

---

## 1. 기호와 정리

$A$는 $n\times n$ SPD 행렬이고 $n\ge2$이며, 고윳값은 $\lambda_1,\dots,\lambda_n$이다. $\mu=\frac1n\sum\lambda_i$, $v=\frac1n\sum(\lambda_i-\mu)^2$로 두고 gap을 다음과 같이 정의한다.
$$G(\lambda)=\log\mu-\tfrac1n\sum_i\log\lambda_i=-\tfrac1n\sum_i\operatorname{log1p}\!\big(\tfrac{\lambda_i-\mu}{\mu}\big).$$
$0<m<M$에 대해 실현 가능 집합은 $\mathcal F=\{\lambda\in[m,M]^n:\ \text{평균 }\mu,\ \text{분산 }v\}$이다.

**가정.** $v>0$으로 둔다. $v=0$이면 $G\equiv0$이므로 다룰 것이 없다.

**보조량.** ($m<\mu$일 때 정의한다)
$$d=\mu-m,\ s=v+d^2,\ p=\tfrac vs,\ q=n(1-p)=\tfrac{nd^2}{s},\ c=\tfrac sd,\ b_\infty=m+c=\mu+\tfrac{v}{\mu-m},$$
$$j=\lfloor q\rfloor\ (\text{단 }q\ge1),\quad k=n-1-j,\quad \theta=q-j\in[0,1),$$
$$\alpha=\frac{cq\theta}{q+\sqrt{jq(1-\theta)}},\qquad \beta=\frac{qc-\alpha}{j},\qquad a=m+\alpha,\ \ b=m+\beta .$$
이것은 $a=m+\frac{nd-\Delta}{j+1}$, $b=m+\frac{jnd+\Delta}{j(j+1)}$, $\Delta=\sqrt{jn(j+1-q)s}$와 같은 식이다.

### 정리 1 (유한 n 정확 양측 경계)

(i) **실현 가능성.** $v>0$일 때 $\mathcal F\ne\emptyset$일 필요충분조건은 아래 세 가지를 이 순서대로 모두 만족하는 것이다.
1. $m<\mu<M$
2. $q\ge1$, 곧 $v\le(n-1)(\mu-m)^2$
3. 2가 성립할 때 계산한 $b$에 대해 $b\le M$

이때 $1\le j\le n-1$이고 $m\le a\le b\le M$이다.

(ii) **정확 상계.** 모든 $\lambda\in\mathcal F$에 대해 $G(\lambda)\le B_n:=\log\mu-\frac1n[k\log m+\log a+j\log b]$이다. 등호는 다중집합이 $\{m^{(k)},a,b^{(j)}\}$일 때, 그리고 그때만 성립한다. 따라서 $B_n=\max_{\mathcal F}G$이다.

(iii) **M 무관성.** $B_n$과 그 극값 스펙트럼은 $M$에 의존하지 않는다.

(iv) **정확 하계.** 위쪽 끝에서 같은 양을 정의한다. $d'=M-\mu$, $s'=v+d'^2$, $q'=nd'^2/s'$, $j'=\lfloor q'\rfloor$, $k'=n-1-j'$, $\theta'=q'-j'$, $c'=s'/d'$로 두고
$$\alpha'=\frac{c'q'\theta'}{q'+\sqrt{j'q'(1-\theta')}},\quad \beta'=\frac{q'c'-\alpha'}{j'},\quad a'=M-\alpha',\quad b'=M-\beta'$$
이라 하자. 그러면 $m\le b'\le a'\le M$이고, 모든 $\lambda\in\mathcal F$에 대해 $G(\lambda)\ge B_n^{\rm low}:=\log\mu-\frac1n[k'\log M+\log a'+j'\log b']$이다. 등호는 다중집합이 $\{b'^{(j')},a',M^{(k')}\}$일 때만 성립한다.

### 정리 2 (연속 상계 B_v와의 비교)

$B_v=\log\mu-p\log m-(1-p)\log b_\infty$는 Bai-Golub(1997)과 Denuit-Lefèvre-Shaked(1998)의 상계다(Known Results). $u=c/b_\infty=1-m/b_\infty\in(0,1)$, $\varphi(x)=-\log(1-x)-x\ge0$, $g(y)=\log b_\infty+\frac{y-c}{b_\infty}-\log(m+y)\ge0$으로 둔다.

(i) **항등식.** $n(B_v-B_n)=(1-\theta)g(0)-g(\alpha)-j\,g(\beta)$이고 $g(0)=\varphi(u)$이다.

(ii) **양쪽 추정.** $0\le B_v-B_n\le\frac{(1-\theta)\varphi(u)}{n}$이다. 첫 부등식이 등호일 필요충분조건은 $q\in\mathbb Z$이다.

(iii) **선도항.** $L(\theta)=(1-\theta)\varphi(u)-\varphi(\sqrt{1-\theta}\,u)$로 두면
$$\Big|B_v-B_n-\tfrac{L(\theta)}{n}\Big|\le\tfrac32\Big(\tfrac cm\Big)^2\tfrac1{nj}=O(n^{-2}).$$
$L(\theta)=\sum_{r\ge3}(1-\theta)\big(1-(1-\theta)^{(r-2)/2}\big)u^r/r$이므로 $\theta\in(0,1)$에서 $L>0$이고 $L(0)=0$이다.

(iv) **사슬.** $B_n\le B_v\le B_\mu\le\log S(M/m)$이다. $B_n<\log S(M/m)$일 필요충분조건은 다음 셋 가운데 하나가 성립하는 것이다: $q\notin\mathbb Z$, $v<(\mu-m)(M-\mu)$, $\mu\ne\mu^*:=(M-m)/\log(M/m)$. 셋 다 실패하면 스펙트럼이 $\{m,M\}$ 위에 Specht 극값 비율로 놓이고, 이때는 등호다.

### 명제 3 (비율 유계성과 비율 최적성)

$h(x;\mu)=\dfrac{\mu\log(\mu/x)+x-\mu}{\mu(x-\mu)^2}$로 둔다(Liao-Berg 2019). 모든 $\lambda\in\mathcal F$에 대해
$$1\le\frac{B_n}{G(\lambda)}\le\frac{h(m;\mu)}{h(M;\mu)}\le\Big(\frac Mm\Big)^2$$
이고, 이 상한은 $n$과 무관하다. 또 $(n,m,M,\mu,v)$만으로 정해지는 어떤 유효 상계 $U$도 $U\ge B_n$을 만족한다. 따라서 모든 $\lambda$에서 $U/G(\lambda)\ge B_n/G(\lambda)$이다.

### 명제 4 (배증 단조성과 비율 수렴)

$(m,\mu,v)$를 고정하고, $\mathcal F(n)\ne\emptyset$인 정수 $r\ge2$를 생각한다.

(a) $B_{rn}\ge B_n$이다. $q_n\notin\mathbb Z$이면 엄격 부등식이다.

(b) $\lambda\in\mathcal F(n_0)$를 $2^t$번 복제한 스펙트럼 $\lambda^{[t]}$에 대해 $R_t:=B_{2^tn_0}/G(\lambda^{[t]})$로 둔다. 그러면 $R_t$는 $t$에 대해 단조 비감소이고 다음을 만족한다.
$$R_t\le\frac{B_v}{G(\lambda)},\qquad \frac{B_v}{G(\lambda)}-R_t\le\frac{\varphi(u)}{2^tn_0\,G(\lambda)} .$$
즉 비율은 증가하지만 수렴하며, 남은 증가분은 배증할 때마다 절반 이하로 줄어드는 포락선 안에 있다.

### 명제 5 (고정 스펙트럼, 느슨한 하한 m↓0)

$\lambda$를 고정하고($\min\lambda_i>0$, $v>0$), $m\in(0,\min\lambda_i]$, $M\ge\max\lambda_i$로 둔다. $q_0=n\mu^2/(\mu^2+v)$, $k_0=n-\lceil q_0\rceil$이라 하면, $m\downarrow0$일 때
$$B_n(m)=\frac{k_0}{n}\log\frac1m+O(1)$$
이다. $B_n$이 유계일 필요충분조건은 $\mu^2>(n-1)v$이다. 유계가 아닐 때는 같은 입력을 쓰는 모든 유효 상계가 같은 속도 이상으로 발산한다.

---

## 2. 증명

### 보조정리 1 (곱 감소 이동)

$m<x\le y<z\le M$이면, 충분히 작은 $\delta>0$마다 $x'+y'+z'=x+y+z$, $x'^2+y'^2+z'^2=x^2+y^2+z^2$, $x'y'z'=xyz-\delta$, $m<x'<y'<z'<z$를 만족하는 $(x',y',z')$가 있다.

*증명.* $P(t)=(t-x)(t-y)(t-z)$, $P_\delta=P+\delta$로 둔다. 두 다항식은 상수항만 다르다. $0<\varepsilon<\min\{x-m,(z-y)/2\}$를 고르되, $x<y$이면 $\varepsilon<(y-x)/2$도 만족하게 한다. 그러면 $P(x-\varepsilon)<0$, $P(y+\varepsilon)<0$, $P(z-\varepsilon)<0$이다.
- $x<y<z$이면 세 인수의 부호를 직접 보면 된다.
- $x=y<z$이면 $P(x\pm\varepsilon)=\varepsilon^2(x\pm\varepsilon-z)<0$이고 $P(z-\varepsilon)=-\varepsilon(z-\varepsilon-x)^2<0$이다.

한편 $P_\delta(x)=P_\delta(y)=P_\delta(z)=\delta>0$이다. $\delta<\min|P(\cdot)|$로 잡으면 중간값 정리에 의해 서로 겹치지 않는 구간 $(x-\varepsilon,x)$, $(y,y+\varepsilon)$, $(z-\varepsilon,z)$에 각각 근이 하나씩 있다. 3차식이므로 이것이 근 전부다. Vieta 관계에 의해 $e_1,e_2$가 보존되므로 합과 제곱합 $e_1^2-2e_2$가 보존되고, 곱은 $e_3-\delta$가 된다. ∎

### 보조정리 1′ (거울상)

$m\le x<y\le z<M$이면 합과 제곱합을 보존하면서 곱을 $\delta$만큼 늘리고 $x<x'<y'<z'<M$을 만족하는 이동이 있다. 증명은 $P-\delta$에 같은 부호 논증을 하면 되고, 근은 $(x,x+\varepsilon)$, $(y-\varepsilon,y)$, $(z,z+\varepsilon)$에 있다. $y=z$인 경우에는 $P(y\pm\varepsilon)=\varepsilon^2(y\pm\varepsilon-x)>0$을 쓴다. ∎

### 보조정리 2 (형태의 유일성)

정수 $j\ge1$, $k=n-1-j\ge0$, $0\le\alpha\le\beta$로 된 다중집합 $\{0^{(k)},\alpha,\beta^{(j)}\}$가 평균 $d$, 2차 적률 $s$를 가질 필요충분조건은 $q=nd^2/s\in[1,n)$, $j\in[q-1,q]$, 그리고 $\alpha,\beta$가 §1의 식인 것이다. 이 다중집합은 유일하다.

*증명.*
1. 조건은 $\alpha+j\beta=nd$, $\alpha^2+j\beta^2=ns$이다. $\alpha$를 소거하면 $j(j+1)\beta^2-2ndj\beta+n^2d^2-ns=0$이고, 판별식/4는 $jn(j+1-q)s$이다. 따라서 $j\ge q-1$이어야 한다.
2. $\alpha\le\beta$는 $\beta\ge nd/(j+1)$(꼭짓점)과 동치다. 그러므로 $\beta$는 큰 근이고 $\alpha=nd-j\beta=\frac{nd-\Delta}{j+1}$이다.
3. $\alpha\ge0$은 $j\le q$와 동치다.
4. $q\notin\mathbb Z$이면 $j=\lfloor q\rfloor$ 하나뿐이다. $q\in\mathbb Z$이면 $j=q-1$일 때 $\alpha=\beta$이고, $j=q$일 때 $\alpha=0$이다. 두 경우 모두 같은 다중집합 $\{0^{(n-q)},(nd/q)^{(q)}\}$를 준다.
5. $q<n$은 $v>0$에서 나온다. $q\ge1$은 음이 아닌 $x_i$에 대해 $\sum x_i^2\le(\sum x_i)^2$인 데서 나온다.
6. 유리화 $\alpha=\frac{nd-\Delta}{j+1}=\frac{n^2d^2-\Delta^2}{(j+1)(nd+\Delta)}$를 $c,q,\theta$로 정리하면 §1의 안정한 식이 된다. ∎

### 정리 1의 증명

**(ii), (iii).** $v>0$이면 $\lambda$가 상수가 아니므로 $m<\mu<M$이다. $\mathcal F$는 공집합이 아닌 콤팩트 집합이고 $\sum\log\lambda_i$는 그 위에서 연속이므로 최솟점 $\lambda^*$가 있다. $\mu$가 고정되어 있으므로 $G$의 최댓점은 곱 $\prod\lambda_i$의 최솟점과 같다.

$E=\{i:\lambda^*_i>m\}\ne\emptyset$로 두고, $i_1$을 $E$ 안에서 값이 가장 작은 첨자로 잡는다. $E\setminus\{i_1\}$ 안에 $\lambda^*_{i_2}<\lambda^*_{i_3}$인 첨자가 있다고 하자. 그러면 $x=\lambda^*_{i_1}\le y<z$이고 $x>m$이므로 보조정리 1에 의해 곱이 엄격히 줄어든다. 이는 최소성에 모순이다. 따라서 $\lambda^*-m=\{0^{(k)},\alpha,\beta^{(j)}\}$ 꼴이다. $|E|=1$이면 $\alpha=0$, $j=1$로 쓴다. 보조정리 2에 의해 이 꼴은 유일하다. 그러므로 최댓점은 모두 이 다중집합이고, 그 값이 $B_n$이다.

이동은 위쪽 제약을 쓰지 않고($z'<z$) 식에도 $M$이 나타나지 않으므로 (iii)이 성립한다.

**(i).** $\mathcal F\ne\emptyset$이면 위에서 $m<\mu<M$이고, 보조정리 2에서 $q\ge1$이며, 최솟점이 $\mathcal F$에 있으므로 $b\le M$이다. 거꾸로 세 조건이 성립하면 $\{m^{(k)},a,b^{(j)}\}\subset[m,M]$은 평균 $\mu$, 분산 $v$를 가진다.

**(iv).** 곱의 최댓점을 생각한다. $E'=\{i:\lambda_i<M\}\ne\emptyset$에서 값이 가장 큰 첨자를 $i_1$로 잡는다. 나머지 가운데 $x<y$가 있으면 $x<y\le z=\lambda_{i_1}<M$이므로 보조정리 1′로 곱을 키울 수 있어 모순이다. 따라서 $M-\lambda=\{0^{(k')},\alpha',\beta'^{(j')}\}$이고 $\alpha'\le\beta'$이다. 이 다중집합의 평균은 $d'$이고 2차 적률은 $v+d'^2=s'$이다. 보조정리 2를 적용하면 끝난다. $b'\ge m$은 최댓점이 $\mathcal F$에 있으므로 자동으로 성립한다. ∎

### 정리 2의 증명

$\psi(y)=\log(m+y)$, $T(y)=\psi(c)+\psi'(c)(y-c)$로 두면 $g=T-\psi\ge0$이다($\psi$가 오목이므로).

**(i).** $k-np=\theta-1$이고 $n(1-p)=q=j+\theta$이므로
$$n(B_v-B_n)=(\theta-1)\psi(0)+\psi(\alpha)+j\psi(\beta)-(j+\theta)\psi(c).$$
$\psi=T-g$를 대입한다. $T$ 부분은 계수 합이 0이고, 1차 항은 $\psi'(c)[\alpha+j\beta-(j+\theta)c]=\psi'(c)[qc-qc]=0$이다. $g(c)=0$이므로 (i)이 남는다. $g(0)=\log(b_\infty/m)-c/b_\infty=\varphi(u)$이고, 일반적으로 $g(c(1-r))=\varphi(ru)$이다.

**(ii).** 위쪽 추정은 $g\ge0$에서 나온다. $B_n\le B_v$는 $B_v$가 $[m,\infty)$ 위의 모든 분포에 대한 상계라는 데서 나온다(Bai-Golub 1997).

등호 조건은 다음과 같다. $H$를 $m$에서 $\log$와 값이 같고 $b_\infty$에서 값과 미분이 같은 2차 Hermite 보간이라 하자. Rolle 정리를 거듭 쓰면
$$\log x-H(x)=\frac{2}{6\xi^3}(x-m)(x-b_\infty)^2$$
이다. 그래서 $x\ge m$에서 $\log x\ge H(x)$이고, 등호는 $x\in\{m,b_\infty\}$일 때만이다. $\frac1n\sum H(\lambda_i)$는 평균과 분산만으로 정해지며 그 값이 $\log\mu-B_v$이다. 따라서 $B_n=B_v$이면 극값 스펙트럼이 $\{m,b_\infty\}$ 위에만 있고, $m$의 개수 $np$가 정수다. 거꾸로 $q\in\mathbb Z$이면 $\alpha=0$, $\beta=c$이므로 등호다.

**(iii).** $r=\sqrt{1-\theta}$, $\alpha_\infty=c(1-r)$로 두면 $L(\theta)=(1-\theta)g(0)-g(\alpha_\infty)$이고, 따라서
$$n(B_v-B_n)-L=g(\alpha_\infty)-g(\alpha)-jg(\beta).$$
급수 표현은 $\varphi(x)=\sum_{r'\ge2}x^{r'}/r'$에서 $r'=2$ 항이 소거되어 나온다. 나머지 항은 두 부분으로 나눠 추정한다.

1. $\rho=\sqrt{j/q}\in[\sqrt{j/(j+1)},1]$로 두면 $\alpha=\dfrac{c\theta}{1+\rho r}$, $\alpha_\infty=\dfrac{c\theta}{1+r}$이므로
$$0\le\alpha-\alpha_\infty=\frac{c\theta r(1-\rho)}{(1+\rho r)(1+r)}\le c\theta(1-\rho^2)=\frac{c\theta^2}{q}\le\frac cq .$$
$\alpha,\alpha_\infty\in[0,c]$이고 $[0,c]$에서 $|g'|\le\frac1m-\frac1{m+c}\le\frac c{m^2}$이므로 $|g(\alpha)-g(\alpha_\infty)|\le\frac{c^2}{m^2q}$이다.
2. $\beta-c=(\theta c-\alpha)/j$이고 $\theta c,\alpha\in[0,c]$이므로 $|\beta-c|\le c/j$이다. $g(c)=g'(c)=0$이고 $y\ge0$에서 $g''=(m+y)^{-2}\le m^{-2}$이므로 $jg(\beta)\le\frac{c^2}{2m^2j}$이다.

둘을 합하면 $|n(B_v-B_n)-L|\le(c/m)^2(1/q+1/(2j))\le\frac32(c/m)^2/j$이다. 그리고 $j\ge q-1=n(1-p)-1$이다.

**(iv).** $B_v\le B_\mu$(등호는 $v=(\mu-m)(M-\mu)$일 때)와 $B_\mu\le\log S(M/m)$(등호는 $\mu=\mu^*$일 때)는 Known Results에 있다. 사슬의 세 부등식이 모두 등호일 때만 $B_n=\log S$이다. ∎

### 명제 3의 증명

$-\log$의 도함수가 오목이므로 $h(\cdot;\mu)$는 감소한다(Liao-Berg 2019). 또 $G(\lambda)=\frac1n\sum h(\lambda_i;\mu)(\lambda_i-\mu)^2$이다. 따라서 $\lambda\in[m,M]^n$이면 $h(M)v\le G(\lambda)\le h(m)v$이다. 극값 스펙트럼도 $[m,M]^n$ 안에 있으므로 $B_n\le h(m)v$이다. $h(x;\mu)$는 $x$와 $\mu$ 사이 $\xi$에 대한 $1/(2\xi^2)$의 가중 평균이므로 $h(m)\le1/(2m^2)$이고 $h(M)\ge1/(2M^2)$이다.

최적성: 극값 스펙트럼 $\lambda^*\in\mathcal F$를 대각행렬로 만든 것에 $U$를 적용하면 $U\ge G(\lambda^*)=B_n$이다. ∎

### 명제 4의 증명

**(a).** $n$차 극값 스펙트럼을 $r$번 복제하면 상자, 평균, 분산이 그대로이므로 $\mathcal F(rn)$의 원소다. 따라서 $B_{rn}\ge B_n$이다.

$q_n\notin\mathbb Z$이면 $\theta>0$이므로 $\alpha>0$이다. 또 $j+1>q$이므로 $\Delta>0$이고 $\alpha<\beta$이다. 즉 $m<a<b$이다. 복제본에는 $a$가 두 개 이상 있으므로 $x=y=a<z=b$에 보조정리 1을 적용할 수 있고, gap이 엄격히 더 큰 원소가 생긴다. 따라서 $B_{rn}>B_n$이다.

**(b).** 복제해도 평균, 분산, $G$는 변하지 않는다. (a)에 의해 $B_{2^{t+1}n_0}\ge B_{2^tn_0}$이므로 $R_t$는 비감소다. 정리 2(ii)에서 $B_N\le B_v$이고 $B_v-B_N\le\varphi(u)/N$이다. 이를 $G(\lambda)$로 나누면 된다. ∎

### 명제 5의 증명

$q(m)=n\,d^2/(d^2+v)$에서 $d=\mu-m$이고, $d^2/(d^2+v)$는 $d$에 대해 엄격 증가한다. 따라서 $m\downarrow0$일 때 $q(m)\uparrow q_0$이고, 항상 $q(m)<q_0$이다. $q_0$가 정수인 경우도 포함해서, 충분히 작은 $m$에서 $j(m)=\lceil q_0\rceil-1$ 곧 $q_0$보다 작은 최대 정수가 된다. 따라서 $k(m)=k_0$이다. 또 $q(m)\ge1$이므로 $q_0>1$이고 $j\ge1$이다.

다음으로 $\alpha(m)$이 양의 극한을 가짐을 보인다. $c\to c_0=(\mu^2+v)/\mu$이다.
- $q_0\notin\mathbb Z$이면 $\theta\to\theta_0>0$이고 $\alpha\to c_0q_0\theta_0/(q_0+\sqrt{j_0q_0(1-\theta_0)})>0$이다.
- $q_0\in\mathbb Z$이면 $\theta\to1$이고 $\alpha\to c_0>0$이다.

$\beta$는 유계이고 $\beta\ge\alpha$이다. 따라서 $\log a,\log b=O(1)$이고 $B_n=-\frac{k_0}n\log m+O(1)$이다.

$k_0=0$일 필요충분조건은 $\lceil q_0\rceil=n$, 곧 $q_0>n-1$이다. 이는 $n\mu^2>(n-1)(\mu^2+v)$, 곧 $\mu^2>(n-1)v$와 같다. 예를 들어 $(1,1,4)$이면 $q_0=2$, $k_0=1$이고 $B_3=\frac13\log\frac1m+O(1)$이다. 발산을 피할 수 없다는 것은 명제 3에서 나온다. ∎

---

## 3. 가정이 계획서의 질문을 덮는가

- 계획서의 입력 $(n,m,M,\mu,v)$, 조건 $0<m<M$, 그리고 모든 $n\ge2$를 그대로 쓴다. 추가 가정은 $v>0$(자명한 경우 제외)과 $\mathcal F\ne\emptyset$뿐이다. 실제 행렬에서 계산한 $(\mu,v)$라면 $\mathcal F\ne\emptyset$은 항상 성립한다. 범위를 좁힌 곳은 없다.
- 하한 $m$이 실제 최소 고윳값보다 느슨한 singular 범주도 덮는다. 이때 $B_n$은 여전히 유효하다. 발산 여부는 명제 5가 정확히 판정하고, 그 발산은 이 입력만 쓰는 모든 상계에 공통이다.
- $q\ge n-1$, 곧 $\mu-\sqrt{(n-1)v}\ge m$이면 $k=0$이 되고, 식은 Rodin(2017, 정리 1)의 $a=\mu-\sqrt{(n-1)v}$, $b=\mu+\sqrt{v/(n-1)}$로 바뀐다. 새로 다루는 부분은 $q<n-1$인 영역 전체이고, 선행연구 조사가 열린 문제로 지목한 영역이 여기다.

## 4. 크기가 커질 때의 예측

아래 수치는 모두 손계산이고, 유효숫자는 약 4~5자리다.

1. **equality 범주.** $\{m^{(k)},a,b^{(j)}\}$이면 모든 $n$에서 $B_n/G=1$이다.

2. **복제 배증.** $(1,2,3,4)$를 $m=1$로 두고 복제한다. 이때 $\mu=2.5$, $v=1.25$, $G=0.121778$, $B_v=0.142308$이다.

   | n | j | a | b | B_n | B_n/G |
   |---|---|---|---|---|---|
   | 4 | 2 | 1.8453 | 3.5774 | 0.125767 | 1.0328 |
   | 8 | 5 | 1.1743 | 3.3651 | 0.137791 | 1.1315 |
   | 16 | 10 | 1.3636 | 3.3636 | 0.138767 | 1.1395 |
   | 32 | 20 | 1.8103 | 3.3595 | 0.140377 | 1.1527 |
   | 64 | 41 | 1.1732 | 3.3372 | 0.141749 | 1.1640 |
   | 극한 | | | | $B_v$ | 1.1686 |

   - 비율은 단조 비감소이고 1.1686 아래에 머문다(명제 4).
   - 배증 한 번의 증가분은 $\theta_n$에 따라 들쭉날쭉하다(0.0080, 0.0132, 0.0113). 다만 $(B_v-B_n)/G\le\varphi(0.7)/(nG)=4.14/n$ 이하다.
   - 같은 상자 $[1,4]$에서 명제 3의 상한은 $h(1)/h(4)\approx2.433$이다.
   - $n(B_v-B_n)$과 $L(\theta)$를 비교하면 $n=8$에서 0.0361 대 0.0357, $n=16$에서 0.0567 대 0.0561이다.

3. **고정 상자의 typical 스펙트럼.** 모든 $n$에서 $1\le B_n/G\le h(m;\mu)/h(M;\mu)$이다. $[1,10]$, $\mu=5.5$이면 이 상한은 약 4.02이다. $[1,10]$ 균등 표본에서는 $n\to\infty$일 때 $B_n/G\to B_v/G_{\rm pop}\approx0.2453/0.1463\approx1.68$로 예측한다. $n$이 작을수록 이 값보다 약간 낮다.

4. **singular 범주.**
   - $m\to M$: 비율 상한 $h(m)/h(M)\to1$이다.
   - $\mu\to m$: $v\le(\mu-m)(M-\mu)\to0$이고 비율 상한은 유한하다.
   - 고정 스펙트럼에 느슨한 $m\downarrow0$: $\mu^2>(n-1)v$이면 $B_n$은 Rodin 값으로 수렴해 유계다. 그 밖에는 $(k_0/n)\log(1/m)$으로 발산한다. 복제로 $n$을 키우면 $(n-1)v$가 커지므로 결국 발산 쪽으로 들어간다. 이것은 명제 3에 의해 모든 유효 상계에 공통이다.

5. **하계.** 모든 경우에 $G\ge B_n^{\rm low}$이고, 등호는 $\{b'^{(j')},a',M^{(k')}\}$에서 성립한다.

## 5. 알려진 결과와의 관계

- $B_\mu$, $B_v$, Specht 상계, Liao-Berg 상하계, Rodin 정리는 Known Results의 출처를 인용했고 다시 증명하지 않았다. 예외는 정리 2(ii)의 "등호이면 $np\in\mathbb Z$" 방향으로, Hermite 오차식으로 보충했다.
- $B_v$와의 차이: $B_v$는 연속 분포에 대한 최적값이라서 $np\notin\mathbb Z$이면 실제 행렬로는 도달할 수 없다. $B_n$은 유한 $n$에서 도달하는 정확한 최댓값이고, 차이의 크기와 선도 계수를 닫힌 형태로 준다.
- Rodin과의 차이: Rodin의 결과는 하한이 활성이 아닌 영역에서만 최적이다. 이 정리는 모든 영역을 덮고 Rodin을 특수한 경우로 포함하며, 하한 쪽 정확한 값도 준다.
- 신규성의 불확실성: "합과 제곱합을 고정하면 변수 대부분이 같아진다"는 구조 원리(검색어 예: equal variable method)가 부등식 문헌에 이미 있을 수 있다. 같은 결과가 상자 제약과 $\log$에 대해 출판되었는지는 확인하지 못했다.

## 6. 반증자에게

- **나는 이번에도 수치 검증을 하지 못했다.** 이 세션에서 Bash 실행이 거부되었다. §4의 표는 손계산이다. $n=8$은 합 20, 제곱합 60이 보존되는 것을 확인했다.
- **권장 계산법.** $\alpha=cq\theta/(q+\sqrt{jq(1-\theta)})$, $\beta=(qc-\alpha)/j$로 계산하고,
  $B_n=-\frac1n[k\log(m/\mu)+\operatorname{log1p}((\alpha-d)/\mu)+j\operatorname{log1p}((\beta-d)/\mu)]$로 계산하기를 권한다. 실현 가능성은 정리 1(i)의 순서대로 검사한다.
- **q가 정수에 가까울 때.** $\lfloor q\rfloor$가 반올림 오차로 흔들려도 보조정리 2에 의해 두 선택이 같은 다중집합을 준다. 그러므로 반례가 아니다.
- **반례 판정 기준.** 아래 가운데 하나라도 나오면 정리가 틀린 것이다. 허용오차는 $10^{-11}$이다.
  - $G>B_n+10^{-11}$, 또는 $G<B_n^{\rm low}-10^{-11}$
  - 실현 가능한 입력에서 $b>M$ 또는 $b'<m$
  - 고정 상자에서 $B_n/G>h(m)/h(M)$
  - 복제 배증에서 $R_t$가 감소하거나 $B_v/G$를 넘음
  - $\mu^2>(n-1)v$인 고정 스펙트럼에서 $m\downarrow0$일 때 $B_n$이 발산함
