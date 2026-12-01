### Candidate Proposals (Diverger 2: Quasi-Monte Carlo and Control Variate Comparison Perspective)

All three candidates strictly obey the evaluation contract: exact function-evaluation budget `n_samples` (never exceeded), finite `float64` outputs, exact closed-form analytic targets, and pure `numpy` / `scipy` CPU-only execution.

---

#### Candidate 1
- **id**: `D2_A`
- **title**: Two-Scale Cross-Fitted OMP Control Variates with Replicate-Level RQMC Gain Shrinkage
- **mechanism**:
  - **Core mathematical structure**: Resolves the dimensional bottleneck of RQMC control variates identified by Hickernell, Lemieux, and Owen (2005). Point-level regression has $n$ samples to identify sparse structure in high dimension $d$, but minimizes pointwise i.i.d. variance rather than RQMC integration-error variance (and introduces in-sample bias). Replicate-level regression optimizes true RQMC error covariance, but has only $R \ll d$ degrees of freedom. `D2_A` decouples these two scales via leave-one-replicate-out (LORO) cross-fitting.
  - **Implementation (`numpy` + `scipy.stats.qmc`)**:
    1. Partition the exact power-of-two budget $n = R \cdot 2^m$ (e.g., $R = 8$, $2^m = n/8$) into $R$ independent scrambled Sobol' nets $U^{(1)}, \dots, U^{(R)}$ via `Sobol(d=dim, scramble=True).random_base2(m)` (keeping the first point).
    2. Define an overcomplete, analytically zero-mean dictionary $\mathcal{D}$ on $[0,1]^d$ combining shifted Legendre polynomials $P_1(2u_j-1), P_2(2u_j-1)$ (capturing smooth monotone trends) and trigonometric harmonics $\cos(2\pi k u_j), \sin(2\pi k u_j)$ for $k \in \{1, 2\}$ (capturing periodic oscillations). Every atom satisfies $\mathbb{E}[\phi_\ell(U)] = 0$ identically.
    3. For each held-out replicate $r \in \{1, \dots, R\}$:
       - **Stage 1 (Point-level sparse compression)**: On the $(R-1)2^m$ training points ($s \ne r$), run Orthogonal Matching Pursuit (OMP) for at most $K$ steps (e.g., $K = \min(8, d)$) to select sparse weights $\hat{w}^{(-r)}$ and form a single 1D composite zero-mean control variate $h^{(-r)}(u) = \sum_{\ell \in S_r} \hat{w}_\ell^{(-r)} \phi_\ell(u)$.
       - **Stage 2 (Replicate-level RQMC gain calibration)**: Compute replicate means $\hat{I}_s(f)$ and $\hat{I}_s(h^{(-r)})$ for $s \ne r$. Estimate the replicate-level RQMC regression slope $\hat{\alpha}_{\text{OLS}}^{(-r)} = \widehat{\mathrm{Cov}}_{\text{rep}}(\hat{I}(f), \hat{I}(h)) / (\widehat{\mathrm{Var}}_{\text{rep}}(\hat{I}(h)) + \epsilon)$, and apply empirical-Bayes / James-Stein shrinkage $\hat{\alpha}^{(-r)} = \max(0, 1 - \frac{1}{(R-3) \hat{\rho}^2 / (1 - \hat{\rho}^2)}) \cdot \hat{\alpha}_{\text{OLS}}^{(-r)}$ (clamped to $[0, 1.5]$) based on the replicate-level squared correlation $\hat{\rho}^2$.
       - Evaluate $\hat{I}_r^{\text{CV}} = \hat{I}_r(f) - \hat{\alpha}^{(-r)} \hat{I}_r(h^{(-r)})$.
    4. Return $\hat{I} = \frac{1}{R} \sum_{r=1}^R \hat{I}_r^{\text{CV}}$. Because $(h^{(-r)}, \hat{\alpha}^{(-r)})$ is independent of $U^{(r)}$ and $\mathbb{E}[h^{(-r)}(U)] = 0$, the estimator is **strictly unbiased** for every finite $n$.
- **Difference from Known Approaches**:
  - Unlike Hickernell, Lemieux, and Owen (2005), which calibrates replicate-level weights on a small fixed set of pre-specified control variates, `D2_A` handles $p = O(d) \gg R$ candidate controls in high dimensions by compressing an overcomplete hybrid Legendre/Fourier dictionary into a 1D composite control variate before replicate-level calibration.
  - Unlike South et al. (2023) (regularized Stein/ZVCV for MCMC) and Oates et al. (2017), `D2_A` is strictly gradient-free (black-box $f(u)$), preserves exact finite-sample unbiasedness via LORO cross-fitting, and explicitly targets RQMC replicate-error covariance rather than pointwise i.i.d. variance.
- **pilot_setup**:
  - Integrands: `smooth_product` ($d \in \{4, 16\}$), `oscillatory_sum` ($d \in \{16, 32\}$), and coupled Genz oscillatory $\cos(2\pi w_1 + \sum_{j=1}^d c_j u_j)$ with exact Kaarnioja (2025) integral ($d \in \{8, 32\}$, equal/permuted $c_j$, both even and odd centered phase $w_1$).
  - Budgets: $n \in \{256, 1024, 4096\}$ ($R = 8$ replicates of $2^m \in \{32, 128, 512\}$).
  - Baselines (identical $n$): `plain_mc_integrate`, scrambled Sobol' RQMC (single net of size $n$, plus $R$-replicate Sobol' of $R \times (n/R)$), antithetic MC, and plain MC + pointwise OLS CV (using the same dictionary).
  - Seeds: 3 pilot seeds (and 20 outer trials for stable RMSE verification within seconds on CPU).
- **kill_if**:
  - Kill if `D2_A` fails to beat both plain MC and naive pointwise-OLS QMC-CV on `oscillatory_sum` ($d=16, 32$) or degrades scrambled Sobol' RMSE by more than 1.5x on `smooth_product` ($d=4, 16$).
  - Key falsification control: Pointwise-OLS QMC-CV (same dictionary $\mathcal{D}$, same $R \cdot 2^m$ Sobol' points, but $\hat{\beta}$ fit directly on point-level covariance without Stage 2 replicate-level shrinkage), which directly tests whether Stage 2 prevents the Hickernell-Lemieux-Owen degradation.
- **Failure Risks**:
  - *Split-budget penalty vs. single Sobol' net*: Splitting $n$ into $R=8$ replicates reduces per-net size from $n$ to $n/8$, which costs up to $8^{3/2} / \sqrt{8} = 8\times$ in theoretical smooth RQMC RMSE if the control variate does not compensate. Mitigation: compare explicitly against both single-net Sobol' and $R$-replicate Sobol' so any net-splitting cost is transparently reported, and test $R \in \{4, 8\}$ sensitivity.
  - *Non-additive coupled integrands*: On high-$d$ Genz oscillatory integrands with large non-decaying $c_j$, additive atoms have near-zero correlation with $f$. Stage 2 shrinkage pulls $\hat{\alpha}^{(-r)} \to 0$ to avoid hurting Sobol', transparently exposing the additive-CV failure boundary.
  - *Pitfall avoidance*: Uses exact power-of-two sub-nets via `random_base2` without dropping the first point (avoiding Owen 2020/2026 pitfalls); tests permuted/equal $c_j$ on coupled Genz oscillatory (avoiding low-effective-dimension and coordinate-ordering bias).

---

#### Candidate 2
- **id**: `D2_B`
- **title**: Cross-Fitted Randomized Nystrom Zero-Mean ANOVA-Sobolev Control Variates
- **mechanism**:
  - **Core mathematical structure**: Transfers Randomized Nystrom low-rank kernel approximation from numerical linear algebra ($O(n M^2)$ time) to gradient-free nonparametric control variates on $[0,1]^d$ using an analytically zero-mean ANOVA-Sobolev reproducing kernel.
  - **Exact zero-mean kernel construction**: Let $B_1(x) = x - \frac{1}{2}$ and $B_2(z) = z^2 - z + \frac{1}{6}$ be the first two Bernoulli polynomials. The 1D kernel $\tilde{k}_1(x, y) = \frac{1}{2} B_2(|x - y|) + B_1(x) B_1(y)$ satisfies $\int_0^1 \tilde{k}_1(x, y)\,dx = 0$ for every $y \in [0,1]$. Therefore, the product ANOVA kernel
    $$k_0(u, v) = \prod_{j=1}^d \left(1 + \frac{\gamma}{d}\,\tilde{k}_1(u_j, v_j)\right) - 1$$
    satisfies $\int_{[0,1]^d} k_0(u, v)\,du = 0$ **identically** for every $v \in [0,1]^d$, every $d \ge 1$, and every $\gamma > 0$, while remaining $O(1)$ in `float64` as $d \to \infty$ due to the $\gamma/d$ scaling. Unlike additive bases, $k_0$ captures smooth monotone trends ($B_1$), periodic oscillations ($B_2$), and **all-order multiplicative interactions** simultaneously.
  - **Implementation (`numpy` + `scipy.linalg` + `scipy.stats.qmc`)**:
    1. Draw $n = R \cdot 2^m$ points as $R$ independent scrambled Sobol' replicates (or $R$ plain MC folds for a direct MC-vs-RQMC control-variate comparison).
    2. For each held-out replicate $r$:
       - Subsample $M \ll (R-1)2^m$ landmark points $\{z_1, \dots, z_M\}$ (e.g., $M = \min(64, n/4)$) strictly from training replicates $s \ne r$.
       - Form the $N_{\text{tr}} \times M$ cross-kernel matrix $K_{NM}$ and $M \times M$ landmark kernel matrix $K_{MM}$ using $k_0$.
       - Solve the ridge-regularized Nystrom normal equations $(K_{NM}^\top K_{NM} + \lambda K_{MM} + 10^{-10} I) w^{(-r)} = K_{NM}^\top (f_{\text{tr}} - \bar{f}_{\text{tr}})$ via `scipy.linalg.solve(..., assume_a='pos')`, choosing $\lambda$ on a tiny log-grid via GCV/leave-one-replicate-out error on training replicates.
       - Define the zero-mean control variate $\hat{g}^{(-r)}(u) = \sum_{m=1}^M w_m^{(-r)} k_0(u, z_m)$ and calibrate a shrunk replicate-level gain $\hat{\alpha}^{(-r)}$ on training replicates $s \ne r$.
       - Evaluate $\hat{I}_r^{\text{CV}} = \hat{I}_r(f) - \hat{\alpha}^{(-r)} \hat{I}_r(\hat{g}^{(-r)})$ on held-out replicate $r$.
    3. Return $\frac{1}{R}\sum_{r=1}^R \hat{I}_r^{\text{CV}}$. Strictly unbiased for all finite $n$.
- **Difference from Known Approaches**:
  - Unlike Oates, Girolami, and Chopin (2017) (Stein Control Functionals), `D2_B` requires **no gradients** of $f$ or $\log p$, avoids $O(n^3)$ full Gram matrix inversion via $O(n M^2)$ Randomized Nystrom projection, and exploits the exact analytic zero-mean property of the ANOVA Bernoulli/Sobolev kernel on $[0,1]^d$.
  - Unlike Bayesian Quadrature, which produces a biased posterior-mean point estimate at $O(n^3)$ cost, `D2_B` uses the Nystrom Sobolev surrogate strictly as a cross-fitted control variate, preserving exact unbiasedness and fair compatibility with both plain MC and scrambled Sobol' RQMC.
- **pilot_setup**:
  - Integrands: `smooth_product` ($d \in \{4, 16, 32\}$), `oscillatory_sum` ($d \in \{16, 32\}$), and coupled Genz oscillatory ($d \in \{8, 32\}$, low/moderate frequency $\|c\|_1 \in \{2, 8\}$ and high frequency $\|c\|_1 = 24$ to trigger the failure regime).
  - Budgets: $n \in \{256, 1024, 4096\}$, $R = 8$, Nystrom landmarks $M = 32$.
  - Baselines (identical $n$): `plain_mc_integrate`, scrambled Sobol' RQMC (single net and $R$-replicate), antithetic MC, and `D2_B` applied on plain MC (isolating kernel-CV gain vs. QMC point-set gain).
- **kill_if**:
  - Kill if `D2_B` (on plain MC) fails to reduce RMSE by at least 2x over `plain_mc_integrate` on `smooth_product` ($d=16$) and moderate-frequency Genz oscillatory ($d=8$), OR if `D2_B` (on Sobol') exceeds 2 seconds per run at $n=4096, d=32$.
  - Key falsification control: `D2_B` with an **additive-only** kernel $k_{\text{add}}(u,v) = \frac{1}{d}\sum_{j=1}^d \tilde{k}_1(u_j, v_j)$ vs. the full multiplicative ANOVA kernel $k_0$, testing whether the all-order interaction term actually drives gains on coupled integrands (`smooth_product`, Genz oscillatory) beyond additive stratification.
- **Failure Risks**:
  - *Curse of dimensionality in kernel concentration*: At high $d$ and high oscillation frequency ($\|c\|_1 \gg 2\pi$), the Sobolev-1 RKHS norm of $f$ grows exponentially and $K_{MM}$ becomes poorly predictive of $f$, causing GCV/shrinkage to collapse $\hat{\alpha}^{(-r)} \to 0$. We will report this exact frequency-dimension threshold as a primary failure regime.
  - *Numerical overflow/underflow in product kernel*: Mitigated by computing $\log(1 + \frac{\gamma}{d}\tilde{k}_1(u_j, v_j))$ or keeping $\frac{\gamma}{d} \le 0.5$ so every factor lies strictly in $[0.5, 1.5]$.
  - *Pitfall avoidance*: Exact power-of-two Sobol' sub-nets (`random_base2`, first point retained); closed-form analytic targets only; replicate-level gain shrinkage prevents MC-optimal kernel weights from degrading RQMC.

---

#### Candidate 3
- **id**: `D2_C`
- **title**: Active-Ridge Characteristic-Function Control Variates via Gradient-Free Sliced Inverse Regression
- **mechanism**:
  - **Core mathematical structure**: Transfers **Single-Index / Sliced Inverse Regression (SIR)** from high-dimensional statistics and pairs it with the **exact closed-form characteristic function and moment generating function of linear projections** on $[0,1]^d$. High-dimensional coupled integrands such as `smooth_product` ($\exp(\frac{1}{d}\mathbf{1}^\top u)$) and Genz oscillatory ($\cos(2\pi w_1 + c^\top u)$) have full $d$-dimensional ANOVA effective dimension in axis-aligned coordinates, yet have **effective dimension 1** along a single unknown projection $\theta^\top u$.
  - **Exact analytic expectation of non-additive ridge controls**: For any vector $\theta \in \mathbb{R}^d$ and any frequency $\omega \in \mathbb{R}$ or rate $\lambda \in \mathbb{R}$, the non-additive ridge functions $\cos(\omega \theta^\top u)$, $\sin(\omega \theta^\top u)$, and $\exp(\lambda \theta^\top u)$ have exact closed-form integrals on $[0,1]^d$ computable in $O(d)$ time:
    $$\mathbb{E}[\cos(\omega \theta^\top U)] = \cos\!\left(\frac{\omega}{2}\sum_{j=1}^d \theta_j\right) \prod_{j=1}^d \mathrm{sinc}\!\left(\frac{\omega \theta_j}{2\pi}\right), \quad \mathbb{E}[\sin(\omega \theta^\top U)] = \sin\!\left(\frac{\omega}{2}\sum_{j=1}^d \theta_j\right) \prod_{j=1}^d \mathrm{sinc}\!\left(\frac{\omega \theta_j}{2\pi}\right)$$
    $$\mathbb{E}[\exp(\lambda \theta^\top U)] = \prod_{j=1}^d \frac{e^{\lambda \theta_j} - 1}{\lambda \theta_j}$$
    using `np.sinc` and `np.expm1(x)/x` (exact limit 1 at 0, zero singularity).
  - **Implementation (`numpy` + `scipy.linalg` + `scipy.stats.qmc`)**:
    1. Partition the exact budget $n = R \cdot 2^m$ into $R$ independent scrambled Sobol' replicates (or plain MC folds).
    2. For each held-out replicate $r$:
       - **Direction discovery (gradient-free SIR)**: Using the training replicates $s \ne r$, sort training points by $f(u_i)$ into $H$ equal-sized slices (e.g., $H = 8$), compute the slice mean vectors $\bar{u}_h \in \mathbb{R}^d$, and extract the leading eigenvector $\hat{\theta}^{(-r)}$ of the between-slice covariance matrix $\Sigma_{\text{SIR}} = \frac{1}{H}\sum_{h=1}^H (\bar{u}_h - \bar{u})(\bar{u}_h - \bar{u})^\top$. Unlike linear OLS, SIR detects both monotone ridge directions and symmetric/oscillatory ridge directions where $\mathrm{Cov}(u, f(u)) = 0$.
       - **1D ridge basis fit**: Project training points onto $z_i = (\hat{\theta}^{(-r)})^\top u_i$. Construct a compact centered ridge dictionary $\{\cos(\omega_k z) - \mu_{c,k}, \sin(\omega_k z) - \mu_{s,k}\}_{k=1}^{K_f} \cup \{\exp(\lambda z) - \mu_e\}$ (e.g., $K_f = 4$ harmonics scaled to the empirical span of $z$, plus 1 exponential atom, with exact analytic means $\mu$). Fit ridge-regularized linear coefficients $a^{(-r)}$ on training points to form the zero-mean ridge control $h^{(-r)}(u)$.
       - **Replicate-level gain calibration**: Estimate the shrunk replicate-level RQMC gain $\hat{\alpha}^{(-r)}$ on training replicates $s \ne r$, and evaluate $\hat{I}_r^{\text{CV}} = \hat{I}_r(f) - \hat{\alpha}^{(-r)} \hat{I}_r(h^{(-r)})$ on held-out replicate $r$.
    3. Return $\frac{1}{R}\sum_{r=1}^R \hat{I}_r^{\text{CV}}$. Strictly unbiased for every finite $n$ regardless of how accurately $\hat{\theta}^{(-r)}$ is estimated.
- **Difference from Known Approaches**:
  - Known control variate methods on $[0,1]^d$ (Hickernell et al. 2005, 2017; South et al. 2023) use axis-aligned polynomial/Fourier bases or gradient-based Stein operators. None combines gradient-free Sliced Inverse Regression with the exact analytic characteristic function / MGF of 1D linear projections on $[0,1]^d$ to build a cross-fitted, non-additive, all-order interaction control variate.
  - Directly targets the hardest regime in the research plan: high-dimensional coupled oscillatory integrands where Sobol', LHS, antithetic sampling, and additive control variates all degrade.
- **pilot_setup**:
  - Integrands: `smooth_product` ($d \in \{8, 32\}$), coupled Genz oscillatory ($d \in \{8, 32, 64\}$, varied phase $w_1$ and frequency $\|c\|_1 \in \{2, 6, 16\}$), and `oscillatory_sum` ($d \in \{16, 32\}$, specifically included as the **non-ridge failure-regime stress test**).
  - Budgets: $n \in \{256, 1024, 4096\}$, $R = 8$.
  - Baselines (identical $n$): `plain_mc_integrate`, scrambled Sobol' RQMC (single net and $R$-replicate), antithetic MC, and `D2_A` (additive sparse CV, to contrast axis-aligned vs. ridge-projected control variates).
- **kill_if**:
  - Kill if `D2_C` fails to beat both `plain_mc_integrate` and scrambled Sobol' RQMC on coupled Genz oscillatory at $d = 32$, $\|c\|_1 = 6$, $n = 1024$, OR if its SIR direction cosine similarity $|\cos\angle(\hat{\theta}, c)|$ stays below 0.5 in that regime.
  - Key falsification control: Replace the SIR-discovered direction $\hat{\theta}^{(-r)}$ with a random unit vector $\theta_{\text{rand}}$ (same ridge dictionary, same cross-fitting), verifying that gains come specifically from active-ridge alignment rather than incidental 1D projection noise.
- **Failure Risks**:
  - *Non-ridge / purely additive oscillatory failure*: On `oscillatory_sum` ($\frac{1}{d}\sum_j (\cos(2\pi u_j) + 0.5 u_j^2)$), the cosine terms have no single ridge direction $\theta^\top u$, so `D2_C` can only capture the weak monotone trend $\frac{1}{2d}\sum u_j^2$ while failing to reduce the cosine variance. This is an informative, structural failure regime that cleanly separates `D2_C` from `D2_A`.
  - *High-frequency Nyquist collapse of SIR*: When $\|c\|_1$ is very large relative to $n$, $\cos(2\pi w_1 + c^\top u)$ wraps around multiple periods within each SIR slice, collapsing the slice means $\bar{u}_h \to \frac{1}{2}\mathbf{1}$ so SIR cannot lock onto $c$. Cross-fitted replicate shrinkage safely pulls $\hat{\alpha}^{(-r)} \to 0$ instead of inflating variance, exposing the exact frequency threshold where gradient-free ridge discovery breaks down.
  - *Pitfall avoidance*: Exact power-of-two Sobol' sub-nets (`random_base2`, first point retained); permuted/equal $c_j$ (no favorable Sobol' coordinate ordering); exact closed-form integrals for both targets and ridge control atoms.
