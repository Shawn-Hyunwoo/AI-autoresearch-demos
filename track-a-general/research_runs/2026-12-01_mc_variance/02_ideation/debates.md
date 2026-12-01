## 토론 1: diverger claude/opus ↔ critic codex/sol

### 1회차 발산자
# Divergent proposals, Diverger 1 (Track A, lens: antithetic variates and stratified variance reduction)

All three candidates share one idea: an antithetic pair is the smallest case of averaging f over a group of symmetries of the unit cube. Which parts of f cancel depends on which group is used. For each coordinate j, split f into a part that is symmetric under the reflection u_j → 1−u_j ("even") and a part that changes sign under it ("odd"). Doing this for every coordinate gives f = Σ_S f_S, where S is the set of coordinates in which f_S is odd. Averaging over a group G removes f_S exactly when some element of G reflects an odd number of the coordinates in S.

- Global antithetic sampling uses G = {identity, reflect all coordinates}. It removes only the parts with |S| odd and keeps every part with |S| even, including the fully even part. That is the failure case listed in the survey's pitfalls.
- The candidates below pick the group (D1_A, D1_B) or pick the method (D1_C).
- Every point in every group orbit counts against n_samples. Budgets are powers of two (n = 2^m) so the scrambled Sobol baseline is not handicapped.

---

## D1_A: Budget-counted pilot choice among symmetry groups (reflection, half-shift, or both)

**Mechanism**
- Candidate maps on [0,1]^d, applied to all coordinates at once:
  - R(u) = 1 − u (reflection)
  - H(u) = (u + 1/2) mod 1 (half-period shift)
  - RH (reflection after shift)
- Candidate groups and their orbit sizes:
  - G0 = {I}
  - G_R = {I, R}
  - G_H = {I, H}
  - G_RH = {I, R, H, RH}, orbit size 4
- What each map cancels:
  - R cancels the odd part of each coordinate.
  - H cancels odd Fourier frequencies. Example: cos(2π(u+1/2)) = −cos(2πu), so the cosine term of `oscillatory_sum`, which R duplicates, is removed exactly by H.
  - For a linear function, the pair correlation is −1 under R and −0.5 under H. This is a hand calculation, not a measurement. It means the pilot should pick R on `smooth_product`.
- Procedure:
  1. Pilot: spend n0 = n/8 evaluations to estimate the within-orbit variance of each group. The pilot points are part of the budget.
  2. Pick the group with the smallest estimated variance per evaluation.
  3. Spend the remaining n − n0 evaluations on that group's orbits.
  4. Final estimate: average all evaluations, pilot included. Note that reusing the pilot points adds a small selection bias. Option (b) drops the pilot points from the final average to remove that bias, and both versions are reported.
- Implementation: about 25 lines of numpy in one script. The orbit is written out inline with `np.mod`.

**Difference from Known Approaches**
- Owen's local antithetic sampling and box folding reflect inside the boxes of a scrambled net. They do not choose between reflection and shift, and they make no choice based on data.
- Pairing by a cyclic shift is close to "rotation sampling" from older Monte Carlo literature. This survey did not verify that, so I do not claim the shift itself as new.
- The claim here is narrower: choosing among symmetry groups using a pilot whose cost is counted in the budget, and reporting the regimes where that choice fails.

**pilot_setup**
- Integrands:
  - `smooth_product` and `oscillatory_sum` at d ∈ {4, 16, 64}
  - the Genz oscillatory family cos(2πw + Σ c·x_i) with equal c ∈ {π, 2π, 4π} and phase w ∈ {0, 1/4, 1/8}, using its closed-form integral
- n = 2^12, 200 replicates for each RMSE, seeds 0–2.
- Holdout (never used for tuning n0 or the candidate set): c ∈ {3π, 6π}, w = 3/16, and d = 32.
- Runtime: a few seconds on CPU.

**kill_if**
- On the holdout set, the adaptive estimator's RMSE is not below the better of plain MC and global antithetic in at least 2/3 of configurations, or a fixed G_RH without a pilot matches it within the seed spread.
- Key falsifying controls:
  - G_RH fixed, no pilot. If it matches, the adaptation adds nothing.
  - An oracle that picks the best group using a separate, large budget. This measures how much the pilot loses.

**Failure risk**
- H creates a jump at the wrap-around point, which may cost accuracy on smooth integrands. The pilot should catch this; if it does not, that is a reported failure regime.
- At c = 4π, H keeps the even frequencies, so the expected gain disappears. This should be reported as a failure regime, not tuned away.
- Spending n/8 on the pilot is a loss whenever the choice is obvious.
- `oscillatory_sum` is additive, so the main claims must rest on the coupled Genz integrands.

---

## D1_B: Antithetic orbits coded by Reed–Muller codes (cancellation of interactions up to order t)

**Mechanism**
- Treat the reflection patterns as a group G = {coordinate sign masks}, a subspace of Z_2^d, instead of using only the all-coordinates mask.
- Take G to be the codewords of a binary linear code C. A component f_S survives averaging only when the indicator vector of S lies in the dual code C^⊥.
- So if C^⊥ has minimum distance > t, every component with 1 ≤ |S| ≤ t cancels exactly. Global antithetic is the special case C = {0, 1}, which cancels only components with |S| odd.
- Construction: the first-order Reed–Muller code RM(1, m) of length 2^m.
  - It has 2^(m+1) codewords and contains the all-ones word, so plain antithetic cancellation is kept.
  - Its dual is the extended Hamming code, with distance 4.
  - Every component with |S| ≤ 3 therefore cancels.
  - At d = 16 (m = 4), the orbit has 32 points.
- Procedure:
  - For each base point u ~ U[0,1]^d, evaluate f on the 32 reflected copies.
  - Use n/32 base points.
  - On every replicate, shuffle which coordinate is assigned to which code column, so no coordinate order is favored.
  - The generator matrix is built inline from the bits of the column index. Only numpy is needed.
- The theory gives a falsifiable prediction: Var = (1/M) · Var(Σ_{S ∈ C^⊥} f_S), where M is the number of base points. Running the same orbits with a different random seed estimates the surviving components, so predicted and measured RMSE can be compared directly.
- This is a transfer from coding theory and design of experiments. A strength-t orthogonal array of sign flips is used as an antithetic design, not as a set of strata.

**Difference from Known Approaches**
- Randomized orthogonal arrays and OA-based Latin hypercubes stratify the levels of each projection. Here the orthogonal array is placed on reflection signs around a random base point.
- Neither the stratification nor the scrambled-net structure is used.
- Owen's local antithetic sampling reflects inside small boxes. Here the reflections are global and code-structured, and which interaction orders cancel is known in advance.
- This combination does not appear in the survey's list. I did not search outside the survey, so I cannot say whether it exists elsewhere.

**pilot_setup**
- Same integrands as D1_A, plus a product-type integrand Π(1 + a(u_j − 1/2)) with a ∈ {0.5, 2}. Its exact integral is 1, and it has odd interactions of every order.
- d ∈ {8, 16, 64}. At d = 64, use RM(1, 6), giving 128-point orbits.
- n = 2^12 or 2^13, 200 replicates, seeds 0–2.
- Baselines: plain MC, global antithetic, scrambled Sobol (`random_base2`), LHS.
- Holdout: unseen values of a and Genz phases, and d = 32.

**kill_if**
- On the holdout integrands with real odd interactions of order 2–3, the RMSE is not clearly below global antithetic, or the measured variance disagrees with the code prediction by more than a factor of 2.
- Key falsifying control: random sign-mask orbits of the same size, with no code structure. If they match, the code structure is not doing the work.

**Failure risk**
- The fully even component f_∅ can never cancel, so in the pure-cosine Genz phase this method is at best equal to plain MC, scaled by orbit size. That case must be reported as the expected failure regime.
- Large orbits reduce the number of independent base points, which can increase variance when the surviving components are large.
- Shuffling coordinates on every replicate addresses the coordinate-ordering bias noted in the survey.
- On `smooth_product`, interactions shrink like 1/d. Gains over antithetic may then be near zero, and that should be reported honestly.

---

## D1_C: Cheap parity spectrum as a budget-counted method selector (analysis candidate)

**Mechanism**
- With n0 = n/16 evaluations, estimate the variance energy in a few buckets:
  - |S| odd vs even
  - low-order vs high-order
  - odd vs even Fourier frequency
- The estimates come from small orbits of D1_A and D1_B: the spread within each orbit and the differences between orbits.
- A fixed rule, written down before the experiment, maps this spectrum to one of {plain MC, antithetic, half-shift, RM orbit, scrambled Sobol, LHS}. The rest of the budget goes to the chosen method.
- This directly answers the research plan's question of when each method wins or loses, as a prediction made before the result is seen.

**Difference from Known Approaches**
- Adaptive QMC and VEGAS-style methods adapt sampling density or the control variate.
- This candidate instead chooses between classes of estimator using a symmetry-based diagnostic whose cost is counted.
- The survey's pitfall section says that measures of how irregular f is (Hardy–Krause variation) predict actual QMC error poorly. This candidate tests whether a parity diagnostic predicts better.

**pilot_setup**
- The union of the D1_A and D1_B integrand grids, giving about 30 configurations.
- n = 2^12, 100 replicates, seeds 0–2.
- The rule is fixed on the training grid. Holdout: a disjoint set of (c, w, a, d).

**kill_if**
- On the holdout set, the selector's RMSE is no better than "always use scrambled Sobol", or it picks the true best method less often than that rule.
- Key falsifying controls:
  - "always Sobol"
  - "always antithetic"
  - an oracle selector

**Failure risk**
- Spending n/16 on the diagnostic is a pure loss wherever Sobol wins anyway. At low d and with smooth f, Sobol will probably win, and that is an acceptable negative result.
- The rule must be frozen before the holdout run to avoid leakage.
- Sobol is compared only at n = 2^m.

---

Ranking if only one can go to the pilot: D1_B first, then D1_A, then D1_C. D1_B makes a falsifiable prediction (code structure → measured variance). D1_A is the cheapest. D1_C depends on the other two.

No files were written or run. All variance and correlation figures above are hand derivations or predictions, not measurements.


### 1회차 비평자
SUMMARY:

Advance D1_B to the pilot. Reject D1_A because its pilot statistic can select the highest-variance estimator, and reject D1_C because its selection rule and equal-budget Sobol branch are underspecified. The supplied run history lists no discarded candidates.

DISCOVERY:

- **D1_A — reject.** The half-shift cancels the cosine term in `oscillatory_sum`, so there is a credible mechanism. The adaptive pilot, however, proposes measuring spread *within* each orbit. The equal-budget criterion is orbit size times the variance of the orbit **mean across independent base points**. A singleton has zero within-orbit spread even when plain MC has substantial variance. The fixed combined orbit is a useful control for the value of adaptation, but the stated kill criterion can pass without beating scrambled Sobol or either fixed single transformation. The oracle can diagnose selection errors at a separate budget. The claimed reuse bias also needs qualification: a fixed, unbiased pilot average combined with an independent, conditionally unbiased production average using fixed weights remains unbiased.
- **D1_B — accept.** The Reed–Muller masks cancel low-order reflection-parity components exactly, including pair interactions that global antithetic sampling retains. The product integrand gives an independent analytic variance check from the surviving terms. Rerunning the same orbit estimator with another seed would only check reproducibility. The equal-size random-mask control is practical and is most informative if it preserves complementary pairs, so both methods retain global antithetic cancellation. The main failure mode is measurable: fully even variation survives, and larger orbits leave fewer independent base points. Group-based projection estimators already exist. The contribution here is the empirical test of this mask design against global antithetic, scrambled Sobol, and LHS at equal cost. [Teng and Kang, *On Accelerating Monte Carlo Integration Using Orthogonal Projections*](https://link.springer.com/article/10.1007/s11009-021-09893-3)
- **D1_C — reject.** The proposal gives neither a computable diagnostic nor a decision rule. The proposed orbit spreads combine parity components, and even an accurate parity summary leaves the projection structure that drives Sobol and LHS performance unresolved. Spending part of a power-of-two budget on the diagnostic also leaves a non-power-of-two production budget for the Sobol branch, with no specified construction. Always-Sobol is a meaningful control, but the stated design cannot tell whether a loss came from the selector or from the Sobol budget split.

NEXT:

Pilot D1_B with the product integrand as the mechanism check and the coupled oscillatory holdout as the failure-regime check. Report holdout RMSE against full-budget scrambled Sobol even if the candidate clears its global-antithetic criterion. This was an analysis-only review. Runtime and empirical RMSE remain unverified.

VERDICT:

```json
{
  "verdicts": [
    {
      "id": "D1_A",
      "verdict": "reject",
      "reason": "Within-orbit spread can favor plain MC by construction, so the pilot cannot reliably select the lowest-variance group at equal cost."
    },
    {
      "id": "D1_B",
      "verdict": "accept",
      "reason": "Exact parity cancellation yields an independently checkable variance prediction, with a practical random-mask control and a measurable failure regime."
    },
    {
      "id": "D1_C",
      "verdict": "reject",
      "reason": "The diagnostic and decision rule are unspecified, and the remaining budget leaves the selected Sobol branch without a defined balanced design."
    }
  ]
}
```

### 최종 판정
- D1_A: reject (1회차) Within-orbit spread can favor plain MC by construction, so the pilot cannot reliably select the lowest-variance group at equal cost.
- D1_B: accept (1회차) Exact parity cancellation yields an independently checkable variance prediction, with a practical random-mask control and a measurable failure regime.
- D1_C: reject (1회차) The diagnostic and decision rule are unspecified, and the remaining budget leaves the selected Sobol branch without a defined balanced design.


## 토론 2: diverger agy/neon ↔ critic claude/opus

### 1회차 발산자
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


### 1회차 비평자
# Critic verdicts on D2_A, D2_B and D2_C (round 1, final)

## Issues shared by all three candidates

- **Holdout leakage.** Each control-variate dictionary contains, or almost contains, the exact functional form of the target integrands:
  - `oscillatory_sum` is in the span of D2_A's Legendre plus Fourier atoms.
  - `smooth_product = exp(θᵀu)` and the Genz oscillatory `cos(2πw₁ + cᵀu)` are exact ridge atoms in D2_C.

  A holdout drawn from the same families will inflate the wins. The plan requires unseen integrand instances, so the holdout needs at least one family outside every dictionary, such as Genz product-peak or corner-peak, or the Sobol' G-function.
- **Missing baseline.** None of the candidates includes Latin Hypercube Sampling (LHS), which the SoTA table lists. LHS is the natural reference on the additive `oscillatory_sum`, where it removes almost all main-effect variance.
- **Unbiasedness holds.** The leave-one-replicate-out argument is valid: the fitted control and gain come only from the other replicates, and the control has zero mean analytically. Reusing f-values from the training replicates also costs no extra evaluations, so the `n_samples` guard is respected.

## D2_A: cross-fitted OMP control variates with replicate-level gain shrinkage

**Plausibility: good.** Both in-repo integrands are close to additive, so additive Legendre and Fourier atoms should capture most of their variance.

**Main test.** The question is whether replicate-level shrinkage prevents the RQMC degradation that Hickernell, Lemieux and Owen (2005) describe, which happens when the control coefficient is fitted on pointwise i.i.d. variance. The pointwise-OLS control isolates exactly that, and the kill_if is concrete and measurable.

**Weaknesses:**
- The gain is calibrated from only 7 replicate means, so it will be very noisy. The James–Stein-style factor uses R−3, but only R−1 replicates are available for training.
- With K = min(8, d), OMP cannot pick all 16 to 32 cosine atoms of `oscillatory_sum`. Gains will be partial there.
- Splitting a single Sobol' net into 8 replicates costs a lot on smooth integrands. The 1.5× guard against single-net Sobol' is the right check for this.
- Novelty is modest: it combines Hickernell, Lemieux and Owen (2005) with sparse regression control variates. For an empirical study that maps regimes, this is acceptable.

**Verdict: accept.** Add LHS and one integrand family outside the dictionary to the pilot.

## D2_B: cross-fitted Nyström kernel control variates with a zero-mean ANOVA-Sobolev kernel

**The zero-mean derivation checks out.** B₂(|t|) = B₂({t}), which is periodic with zero mean. B₁ also integrates to zero. The product of factors (1 + a·k̃) therefore integrates to 1, and subtracting 1 gives 0.

**Weaknesses:**
- **The kill_if bar is too low.** Beating plain MC by 2× on `smooth_product` at d=16 proves nothing: that integrand is nearly linear in Σu, so a single linear control already passes.
- **The interaction claim is weak.** The kernel's selling point is all-order interactions, but the γ/d scaling shrinks the interaction terms as d grows. In the high-d regime it behaves close to an additive kernel.
- **Little new information.** It overlaps with kernel control functionals (Oates et al. 2017) and kernel quadrature that use an analytic kernel mean. It adds three tuning knobs (γ, λ, M), and on these integrands it is largely redundant with D2_A.

**Verdict: reject.**

## D2_C: control variates along a direction found by sliced inverse regression (SIR)

**The closed-form integrals are correct.** The sinc and exp-product formulas check out.

**The core premise is false.** The candidate says SIR finds ridge directions where Cov(u, f) = 0. SIR fits a direction from the average of u within slices of f.
- Take f = g(cᵀ(u − ½·1)) with g even. This is the even-phase Genz case, the plan's headline failure regime.
- Reflecting u → 1 − u leaves both f and the uniform density unchanged.
- So E[u | f] = ½·1 in every slice, and SIR returns no direction at all.

So SIR fails exactly where the candidate says it adds value. Where it does work (monotone or odd-phase cases), a plain least-squares direction Cov(u, f) would recover roughly the same θ. The proposal includes no least-squares-direction control, so the contribution of SIR cannot be isolated. The random-direction control is too weak to do that job.

**The kill_if is underspecified.** It does not fix the phase w₁, and the outcome swings from a pass in odd phase to a guaranteed failure in even phase.

**Verdict: reject.**

```json
{"verdicts": [
{"id": "D2_A", "verdict": "accept", "reason": "Plausible on the near-additive in-repo integrands; the pointwise-OLS control directly tests whether replicate-level shrinkage avoids the Hickernell-Lemieux-Owen RQMC degradation; kill_if is concrete, unbiasedness holds, and runs take seconds on CPU. Pilot should add an LHS baseline and a holdout integrand family outside the Legendre/Fourier dictionary."},
{"id": "D2_B", "verdict": "reject", "reason": "Kill bar is trivial (2x over plain MC on a nearly linear smooth_product); the gamma/d scaling makes the kernel close to additive at high d, which undercuts its all-order-interaction claim; overlaps with kernel control functionals / kernel quadrature and is largely redundant with D2_A while adding three tuning knobs."},
{"id": "D2_C", "verdict": "reject", "reason": "Core premise is false: for an even link around the cube center, symmetry under u -> 1-u forces every SIR slice mean to 1/2*1, so SIR fails exactly in the even-phase oscillatory regime it targets; where it works, a least-squares direction does the same and no such control is included; kill_if leaves the phase unspecified and the ridge dictionary hard-codes the test families' functional forms."}
]}
```


### 최종 판정
- D2_A: accept (1회차) Plausible on the near-additive in-repo integrands; the pointwise-OLS control directly tests whether replicate-level shrinkage avoids the Hickernell-Lemieux-Owen RQMC degradation; kill_if is concrete, unbiasedness holds, and runs take seconds on CPU. Pilot should add an LHS baseline and a holdout integrand family outside the Legendre/Fourier dictionary.
- D2_B: reject (1회차) Kill bar is trivial (2x over plain MC on a nearly linear smooth_product); the gamma/d scaling makes the kernel close to additive at high d, which undercuts its all-order-interaction claim; overlaps with kernel control functionals / kernel quadrature and is largely redundant with D2_A while adding three tuning knobs.
- D2_C: reject (1회차) Core premise is false: for an even link around the cube center, symmetry under u -> 1-u forces every SIR slice mean to 1/2*1, so SIR fails exactly in the even-phase oscillatory regime it targets; where it works, a least-squares direction does the same and no such control is included; kill_if leaves the phase unspecified and the ridge dictionary hard-codes the test families' functional forms.
