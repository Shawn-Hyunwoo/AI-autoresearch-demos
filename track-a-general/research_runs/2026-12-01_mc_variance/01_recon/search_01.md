# Prior-work survey, researcher 1, Track A: variance-reduced MC vs. plain MC and scrambled Sobol' on analytic integrands

I opened 16 sources and confirmed what each one says. Items whose text I did not open are marked **unverified**. I modified no files. One Bash call, to extract text from a PDF, was denied, so I read that PDF with the Read tool instead.

## 1. Classical state of the art and reported numbers for this task

There is no single leaderboard for "RMSE against the exact integral at a fixed n_samples". The usual reference point is scrambled Sobol' randomized quasi-Monte Carlo (RQMC), compared with plain MC at the same total budget. RQMC randomizes a low-discrepancy point set so that each estimate is unbiased and independent replicates give a variance estimate.

- **RQMC rates and a fixed-budget comparison.** For integrands of bounded Hardy–Krause variation, QMC error is O(n^{-1+ε}). For smooth enough integrands, RQMC root mean squared error is O(n^{-3/2+ε}). Table 1 compares scrambled Sobol' with direction numbers from Joe–Kuo 2008, Matoušek scrambling, R=10 replicates and n=2^m, against plain MC using nR points. It covers 5 emulator functions (Borehole, OTL Circuit, Piston, Robot Arm, Wing Weight) in 6 to 10 dimensions. The variance ratios run from 3.40 (Robot Arm, n=2^10) up to 2.72×10^14 (OTL Circuit, n=2^19). Owen attributes the large gains to low dimension, bounded closed-form functions, and ANOVA structure dominated by main effects. (ANOVA here means splitting the function into parts that depend on one variable, two variables, and so on.) Owen also says R=10 replicates are too few to be confident about the variance ratio.
  Source: A. B. Owen, 2026, "Randomized quasi-Monte Carlo integration", arXiv:2608.17143. **Opened and confirmed** (pages 1–3).
- **Same paper, practical warning.** Rules built for n=2^m can be "much worse" at n=1000 than at 1024, and even worse than at n=512. Skipping or thinning points can hurt the convergence rate. Empirical MSE rates are often not integers, and the best rates appear only at large n when s is large. Source: arXiv:2608.17143. **Opened and confirmed.**
- **Original n^{-3} variance result.** Owen, 1997, "Scrambled net variance for integrals of smooth functions", Annals of Statistics, projecteuclid euclid.aos/1031594731. The claim is variance O(n^{-3}(log n)^{s-1}). **Unverified** (search snippet only).
- **Practitioner survey.** P. L'Ecuyer, 2018, "Randomized quasi-Monte Carlo: An introduction for practitioners", MCQMC 2016, Springer PROMS 241, pp. 29–52, GERAD G-2018-21. It covers unbiasedness, conditions for faster variance decay than MC, why RQMC works in high dimensions, and Markov chains. **Abstract opened and confirmed.**
- **Tutorial.** Hickernell, Kirk and Sorokin, 2025, "Quasi-Monte Carlo Methods: What, Why, and How?", arXiv:2502.03644. The running example is the Keister integral, with μ ≈ −2.327303729298 at d=6, an exact reference value. **Opened and confirmed** (partly).

## 2. Benchmark integrand families and methodological criticism

- **Genz test families (1984).** There are six families: oscillatory, product peak, corner peak, Gaussian peak, continuous, discontinuous. The a-parameters set difficulty; larger a means more oscillation and a harder integral. The u-parameters barely affect difficulty. Exact integrals are available analytically. Reference: Genz, 1984, "Testing multidimensional integration routines", Proc. Tools, Methods and Languages for Sci. & Eng. Computation, pp. 81–94. Pages: https://www.sfu.ca/~ssurjano/integration.html and /oscil.html. **Opened and confirmed.** The explicit formula cos(2πu₁+Σaᵢxᵢ) was an image on that page; the TESTPACK search snippet describes it as "the cosine of a linear form" (**formula unverified**).
- **Sobol' G-function.** The exact integral is 1. The aᵢ values set how much each variable matters (0 very important, 1 relatively important, 9 not important, 99 negligible). Kucherenko et al. (2011) set a = 6.52 to get "Type B" behaviour: low-order terms dominate and effective dimension is small. Page: https://www.sfu.ca/~ssurjano/gfunc.html. **Opened and confirmed** (the formula itself was an image).
- **Kucherenko, Albrecht, Saltelli, 2015.** "Exploring multi-dimensional spaces: a Comparison of Latin Hypercube and Quasi Monte Carlo Sampling Techniques", arXiv:1505.02350. Sobol' QMC was generally best. LHS was better only for limited function types at small n. The conclusion was that QMC is "the safest bet" for functions of unknown type. **Abstract opened and confirmed.** The A/B/C function-type classification and effective-dimension definitions are **unverified**.
- **Criticism 1: the benchmark may be too easy.** Owen (2026) says the large RQMC gains on the emulator functions come from low dimension and main-effect dominance. Read the other way, low-effective-dimension, smooth, monotone integrands are a setting where a classical method wins almost automatically (arXiv:2608.17143, **confirmed**). Effective dimension comes from Caflisch, Morokoff and Owen, 1997, J. Comput. Finance, DOI 10.21314/JCF.1997.005: it is the number of variables or interaction orders that carry most (e.g. 99%) of the variance. **Unverified**; definitions and figures came from search snippets only.
- **Criticism 2: unfair sample sizes.** SciPy's `scipy.stats.qmc` documentation says: "Changing the sample size by even one can degrade their performance, even their rate of convergence". Its example is that n=100 can be worse than n=64. https://docs.scipy.org/doc/scipy/reference/stats.qmc.html. **Opened and confirmed.**
  - Owen, 2020/2021, "On dropping the first Sobol' point", arXiv:2008.08051, MCQMC 2020. Skipping the first point breaks the digital-net structure, and with scrambling it can increase error by a factor proportional to √n. Powers of 10 are given as a harmful example. **Abstract opened and confirmed.**
  - Pamphile T. Roy, 2026, "LAT: a Latinized aperiodic tiling for any sample size", arXiv:2609.31593. Sobol' is more accurate at powers of 2, but at other n its error is one to two orders of magnitude larger. **Abstract opened and confirmed.**
- **Implication for this plan.** If n_samples is not a power of 2, the Sobol' baseline is unfairly handicapped. Results should be reported both at n=2^m and at other n.
- **Criticism 3: failure in high nominal dimension.**
  - Suzuki, 2025/2026, "Coarse scrambling for Sobol' and Niederreiter sequences", arXiv:2510.02111. Scrambled Sobol' suffers a curse of dimensionality; coarse scrambling keeps the same O(n^{-3+ε}) variance while its gain coefficient grows only logarithmically in dimension. **Abstract confirmed.** The claim that it is "worse than plain MC" appeared only in a search snippet and is **unverified**.
  - Ye, Zhu and Pan, 2026, "Robust high-dimensional integration using medians of coarsely scrambled Sobol' sequences", arXiv:2609.05979. Classical RQMC error bounds grow exponentially in s. **Abstract confirmed.**
- **Gap.** I found no study that directly reports scrambled Sobol' against MC on the high-dimensional Genz oscillatory function. That supports the plan's "failure regimes" question as new ground, but stays at the level of "I could not find one".

## 3. Prior work on the methods the plan covers

- **Antithetic variates: variance formula.** Var = [Var(Y₁)+Var(Y₂)+2Cov(Y₁,Y₂)]/4, which is reduced only when Cov < 0. For ∫1/(1+x)dx the standard error falls from 0.00255 to 0.00063. https://en.wikipedia.org/wiki/Antithetic_variates. **Opened and confirmed.** The page does not discuss a monotonicity condition.
- **Antithetic sampling and monotonicity.** For monotone g, Corr(g(U), g(1−U)) ≤ 0. Non-monotone integrands can increase variance (Brandimarte, AntSamp.PDF, Example 4.6). **Unverified**: the PDF text could not be extracted.
  - Another lecture note says antithetic sampling works when the odd part of the function has more variance than the even part. **Unverified.**
  - Original paper: Hammersley and Morton, 1956, "A new Monte Carlo technique: antithetic variates", Proc. Cambridge Phil. Soc. **Unverified**; seen only in search results.
- **My own derivation (not from a source).** For the oscillatory family f(x)=cos(2πu+Σaᵢxᵢ), the antithetic point gives f(1−x)=cos(2πu+Σaᵢ−Σaᵢxᵢ). The pair is a reflection about the centre of the domain, so the sign of the covariance depends on 2πu+Σaᵢ/2. If the integrand is roughly even about the centre, the covariance is positive and variance roughly doubles. This makes it a natural candidate for the plan's "failure regime" setting.
- **Control variates with QMC.** Hickernell, Lemieux and Owen, 2005, "Control Variates for Quasi-Monte Carlo", Statistical Science 20(1):1–31, DOI 10.1214/088342304000000468. The optimal control-variate coefficient under QMC differs from the MC one; the example is a 16-dimensional finance integral. **Unverified**: the Project Euclid page loaded empty, so this comes from search snippets.
- **Adaptive QMC with control variates.** Hickernell, Jiménez Rugama and Li, 2017, "Adaptive Quasi-Monte Carlo Methods for Cubature", arXiv:1702.01491. Error bounds come from discrete Fourier transforms, and control variates are supported. Examples are multivariate-normal orthant probabilities, a Bratley-type function, and an Asian option. The Genz families are not used. **Abstract confirmed**; the list of examples is from a summary.

## 4. Commonly reported variants

- **Median-of-means RQMC.** Take the median of independent RQMC replicates instead of the mean.
  - Pan and Owen, 2022, "Super-polynomial accuracy of multidimensional randomized nets using the median-of-means", arXiv:2208.05078. For analytic f the error is O(n^{-c log n / s}) with c < 0.21. **Abstract confirmed.**
  - One-dimensional version: arXiv:2111.12676, Math. Comp. 2023. Dimension-independent version: Pan, 2025, arXiv:2505.13815. Both **unverified** (search snippets only).
- **How many replicates R.** Jain, Hickernell, Owen and Sorokin, 2025/2026, "Empirical Bernstein and betting confidence intervals for RQMC", arXiv:2504.18677. With total budget N split as R×n, the optimal n grows slowly with N. **Abstract confirmed.** This bears on how the plan splits its budget between replicates and points per replicate.
- **Choice of scramble and direction numbers.** Owen (2026) recommends Joe–Kuo direction numbers, Matoušek linear scrambling and R=10 as a default (**confirmed**). Coarse scrambling is the 2025–2026 alternative (arXiv:2510.02111, **confirmed**).

## 5. Points to carry into the plan

- Fix the budget at n=2^m for the Sobol' baseline, or report both 2^m and other n. Otherwise the comparison is unfair (SciPy docs, arXiv:2008.08051, arXiv:2609.31593).
- Smooth, monotone, low-effective-dimension integrands are a setting where Sobol' and antithetic sampling win almost by default, so "outperforms" claims there carry little weight (arXiv:2608.17143). The failure-regime experiments should use the oscillatory family with tuned a and u, and high nominal dimension.
- The holdout set should use new Genz a and u parameter draws or new dimensions. Genz parameters are random draws by design, so they fit this naturally.

## Search queries used

- Genz test functions multidimensional integration oscillatory product peak corner peak Gaussian continuous discontinuous
- Owen randomized quasi-Monte Carlo scrambled Sobol RMSE n^{-3/2} variance rate
- antithetic variates variance increase non-monotone integrand condition
- quasi-Monte Carlo effective dimension high-dimensional integration Caflisch Morokoff Owen
- Owen "On dropping the first Sobol' point" arXiv
- QMCPy LDData benchmark randomized quasi-Monte Carlo test integrands Keister function
- L'Ecuyer "Randomized quasi-Monte Carlo: An introduction for practitioners" 2016
- Hickernell Lemieux Owen "Control variates for quasi-Monte Carlo" Statistical Science 2005
- median of means randomized quasi-Monte Carlo Pan Owen super-polynomial arXiv
- Sobol g-function test integrand quasi-Monte Carlo high dimension benchmark Kucherenko
- Owen Monte Carlo theory methods and examples chapter antithetic sampling statweb
- "Randomized quasi-Monte Carlo integration" arXiv 2608.17143
- scrambled Sobol oscillatory Genz function high dimension QMC no advantage over Monte Carlo nominal dimension
- Owen 2022 "sample sizes" Sobol scipy.stats.qmc Roy Owen Virtanen QMCPy scipy paper arXiv

Sources:
- [Owen 2026, arXiv:2608.17143](https://arxiv.org/pdf/2608.17143)
- [Owen, On dropping the first Sobol' point](https://arxiv.org/abs/2008.08051)
- [L'Ecuyer, GERAD G-2018-21](https://www.gerad.ca/en/papers/G-2018-21)
- [Hickernell–Lemieux–Owen 2005](https://projecteuclid.org/journals/statistical-science/volume-20/issue-1/Control-Variates-for-Quasi-Monte-Carlo/10.1214/088342304000000468.full)
- [Pan & Owen, arXiv:2208.05078](https://arxiv.org/abs/2208.05078)
- [Jain et al., arXiv:2504.18677](https://arxiv.org/abs/2504.18677)
- [SFU integration test problems](https://www.sfu.ca/~ssurjano/integration.html)
- [SFU G-function](https://www.sfu.ca/~ssurjano/gfunc.html)
- [Kucherenko et al., arXiv:1505.02350](https://arxiv.org/abs/1505.02350)
- [Wikipedia: Antithetic variates](https://en.wikipedia.org/wiki/Antithetic_variates)
- [Brandimarte AntSamp.PDF](https://staff.polito.it/paolo.brandimarte/AntSamp.PDF)
- [Hickernell–Kirk–Sorokin, arXiv:2502.03644](https://arxiv.org/abs/2502.03644)
- [Hickernell et al., arXiv:1702.01491](https://arxiv.org/abs/1702.01491)
- [Suzuki, arXiv:2510.02111](https://arxiv.org/abs/2510.02111)
- [Ye–Zhu–Pan, arXiv:2609.05979](https://arxiv.org/abs/2609.05979)
- [Roy, arXiv:2609.31593](https://arxiv.org/abs/2609.31593)
- [SciPy qmc docs](https://docs.scipy.org/doc/scipy/reference/stats.qmc.html)
- [Caflisch–Morokoff–Owen 1997](https://dx.doi.org/10.21314/JCF.1997.005)
- [Owen 1997 Annals](https://projecteuclid.org/euclid.aos/1031594731)
