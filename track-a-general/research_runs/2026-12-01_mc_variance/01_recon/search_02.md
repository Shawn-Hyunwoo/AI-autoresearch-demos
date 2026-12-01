## Track A Literature Survey: Variance-Reduced Monte Carlo and QMC in High-Dimensional Integration

Note on verification status: In this environment, literature was retrieved and cross-checked using `search_web` grounded source summaries (publisher pages, arXiv, Project Euclid, institutional repositories). Full PDFs were not directly downloaded or opened, so items confirmed through grounded search metadata/summaries are marked `Verified via web search summary (full text not opened)`, and any exact numerical metrics not explicitly quoted in the retrieved summaries are marked `Unverified` rather than estimated from memory.

---

### 1. Classical SoTA: Methods, Test Functions, Convergence Rates, and Settings

- **Scrambled Digital Nets / Randomized Quasi-Monte Carlo (RQMC) for Smooth Integrands**
  - Owen proved that Owen-scrambled $(t,m,s)$-nets (such as scrambled Sobol' sequences with $N = 2^m$) achieve $O(N^{-3/2+\epsilon})$ root mean square error (RMSE) on sufficiently smooth integrands on $[0,1]^s$, compared to $O(N^{-1/2})$ for plain Monte Carlo, while providing unbiased estimates across independent randomizations.
  - Source: Art B. Owen (1997), "Scrambled net variance for integrals of smooth functions", *The Annals of Statistics*, 25(4), 1541-1562, DOI: `10.1214/aos/1031594731`.
  - Status: Verified via web search summary (full text not opened).

- **High-Dimensional Sobol' Direction Numbers (Standard Implementation Baseline)**
  - Constructed Sobol' sequence direction numbers up to dimension $d = 21,201$ by optimizing $t$-values of two-dimensional projections; these direction numbers form the standard SoTA Sobol' implementation used in modern scientific libraries (including `scipy.stats.qmc.Sobol`).
  - Source: Stephen Joe and Frances Y. Kuo (2008), "Constructing Sobol sequences with better two-dimensional projections", *SIAM Journal on Scientific Computing*, 30(5), 2635-2654, DOI: `10.1137/070709359`.
  - Status: Verified via web search summary (full text not opened).

- **Empirical Comparison of Classical QMC Sequences vs. Plain MC**
  - Benchmarked Halton, Sobol', and Faure sequences against pseudo-random Monte Carlo across low to high dimensions and smooth to discontinuous integrands; showed Halton works well only in low dimensions ($d \le 6$) before degrading from prime-base correlations, while Sobol' scales better in higher dimensions, though QMC advantage shrinks toward MC rates on high-dimensional or non-smooth integrands.
  - Source: William J. Morokoff and Russel E. Caflisch (1995), "Quasi-Monte Carlo Integration", *Journal of Computational Physics*, 122(2), 218-230, DOI: `10.1006/jcph.1995.1209`.
  - Status: Verified via web search summary (full text not opened).

- **Low-Discrepancy Sequence Implementation and Empirical Tests**
  - Early systematic software implementation and empirical error benchmark comparing Sobol', Faure, and Niederreiter low-discrepancy sequences on multidimensional test integrals (exact numerical RMSE tables from the paper were not directly read).
  - Source: Paul Bratley, Bennett L. Fox, and Harald Niederreiter (1992), "Implementation and Tests of Low-Discrepancy Sequences", *ACM Transactions on Modeling and Computer Simulation (TOMACS)*, 2(3), 195-213, DOI: `10.1145/146382.146385`.
  - Status: Metadata verified via web search summary; specific numerical RMSE values: Unverified.

- **Practitioner Guide and Classical Variance-Reduction Synthesis**
  - Surveys practical RQMC estimators (randomly shifted lattice rules, Owen-scrambled Sobol' nets), unbiased variance estimation via independent replications, and integration with classical variance reduction.
  - Source: Pierre L'Ecuyer (2018), "Randomized Quasi-Monte Carlo: An Introduction for Practitioners", in *Monte Carlo and Quasi-Monte Carlo Methods: MCQMC 2016*, Springer Proceedings in Mathematics & Statistics, vol. 241, DOI: `10.1007/978-3-319-91436-7_2` (open manuscript: `https://inria.hal.science/hal-01561550`).
  - Status: Verified via web search summary (full text not opened).

---

### 2. Representative Benchmark Suites and Methodological Criticisms

- **Genz Test Integrand Suite (Standard 6-Family Benchmark)**
  - Introduced six parameterized integrand families on $[0,1]^d$ (Oscillatory, Product Peak, Corner Peak, Gaussian, Continuous, Discontinuous) with controllable difficulty/frequency and random shift parameters to stress-test multidimensional integration routines as dimension and difficulty grow.
  - Source: Alan Genz (1984), "Testing multidimensional integration routines", *Proc. Int. Conf. on Tools, Methods and Languages for Scientific and Engineering Computation*, Elsevier North-Holland, pp. 81-94; Alan Genz (1987), "A package for testing multiple integration subroutines", *Numerical Integration*, NATO ASI Series C, vol. 203, Springer, pp. 337-340, DOI: `10.1007/978-94-009-3889-2_33`.
  - Status: Verified via web search summary (full text not opened).

- **Critique: Historical Absence of Exact Closed-Form Solutions for Genz Integrals**
  - Pointed out that explicit closed-form analytic solutions for Genz's test families were historically missing in the literature, forcing benchmarks to rely on "overkill" numerical approximations as ground truth; derived explicit closed-form solutions for all Genz families to enable exact RMSE evaluation.
  - Source: Vesa Kaarnioja (2025, online Dec 2024), "Explicit solutions of Genz test integrals", *Applied Mathematics Letters*, 163, 109444 (hosted via Refubium, Freie Universitat Berlin).
  - Status: Verified via web search summary (full text not opened).

- **Critique: Effective Dimension vs. Nominal Dimension in High-Dimensional Benchmarks**
  - Demonstrated that nominally high-dimensional financial benchmarks (e.g., $d = 360$ mortgage-backed securities) often have low effective dimension (truncation or superposition sense), explaining why QMC easily beats MC despite worst-case Koksma-Hlawka bounds. Wang and Fang (2003) formalized ANOVA-based effective dimension and critiqued naive dimension-reduction assumptions, showing that coordinate transformations (Brownian bridge vs. PCA) can sometimes alter smoothness or mixed derivatives unfavorably for QMC.
  - Source: Russel E. Caflisch, William J. Morokoff, and Art B. Owen (1997), "Valuation of mortgage-backed securities using Brownian bridges to reduce effective dimension", *Journal of Computational Finance*, 1(1), 27-46; Xiao-Qun Wang and Kai-Tai Fang (2003), "The effective dimension and quasi-Monte Carlo integration", *Journal of Complexity*, 19(2), 101-124, DOI: `10.1016/S0885-064X(03)00003-7`.
  - Status: Verified via web search summary (full text not opened).

- **Critique: Koksma-Hlawka Variation vs. Empirical Variance**
  - Showed empirically that Hardy-Krause variation in the Koksma-Hlawka inequality poorly predicts empirical QMC error across test integrands, whereas standard integrand variance is a more reliable practical predictor of error behavior.
  - Source: William J. Morokoff and Russel E. Caflisch (1995), "Quasi-Monte Carlo Integration", *Journal of Computational Physics*, 122(2), 218-230, DOI: `10.1006/jcph.1995.1209`.
  - Status: Verified via web search summary (full text not opened).

- **Critique: Sample-Size Structure and Dropping the First Sobol' Point**
  - Showed that common MC habits such as skipping the first Sobol' point (burn-in or avoiding the origin) break the $(t,m,s)$-net balance at $N = 2^m$ and can degrade scrambled QMC RMSE by a factor proportional to $\sqrt{n}$. This is a direct evaluation pitfall when comparing Sobol' QMC against plain MC at arbitrary non-power-of-two sample budgets.
  - Source: Art B. Owen (2020/2022), "On dropping the first Sobol' point", arXiv:2008.08051 (published in *Monte Carlo and Quasi-Monte Carlo Methods*, 2022).
  - Status: Verified via web search summary (full text not opened).

---

### 3. Prior Applications of Similar Variance-Reduction Methods and Failure Regimes

- **Antithetic Variates: Monotone Gains and Non-Monotone / Oscillatory Failure Regime**
  - Introduced pairing $(U, 1-U)$ so variance reduces if and only if $\operatorname{Cov}(h(U), h(1-U)) < 0$, which is guaranteed for monotone functions. On non-monotone, symmetric, or oscillatory functions (e.g., $(u-0.5)^2$ or $\cos(2\pi u)$, where $h(u) = h(1-u)$), pairwise covariance becomes positive and antithetic sampling inflates variance relative to plain MC under the same evaluation budget. (Directly relevant to `smooth_product` vs. `oscillatory_sum` in [estimator.py](file://<repo>/src/estimator.py).)
  - Source: John M. Hammersley and Keith W. Morton (1956), "A new Monte Carlo technique: antithetic variates", *Mathematical Proceedings of the Cambridge Philosophical Society*, 52(3), 449-475; Art B. Owen (2013), *Monte Carlo Theory, Methods and Examples*, Chapter 8: Variance Reduction, URL: `https://artowen.su.domains/mc/`.
  - Status: Verified via web search summary (full text not opened).

- **Latin Hypercube Sampling (LHS): Additivity-Driven Variance Reduction**
  - Proved that LHS is asymptotically never worse than plain MC for the same sample budget, and that LHS asymptotically eliminates the variance of all additive main effects in the ANOVA decomposition. Consequently, LHS yields large variance reductions on additive integrands (even non-monotone oscillatory sums), whereas its gain diminishes on functions dominated by high-order coordinate interactions.
  - Source: Michael Stein (1987), "Large Sample Properties of Simulations Using Latin Hypercube Sampling", *Technometrics*, 29(2), 143-151.
  - Status: Verified via web search summary (full text not opened).

- **Control Variates Combined with QMC / RQMC: Pitfall of MC-Optimal Weights**
  - Demonstrated that optimal control-variate coefficients derived for i.i.d. Monte Carlo are generally not optimal for QMC or RQMC and can degrade QMC accuracy; effective control variates under RQMC depend on the correlation of RQMC integration errors (higher-frequency / mixed-derivative components) rather than global sample correlation alone.
  - Source: Fred J. Hickernell, Christiane Lemieux, and Art B. Owen (2005), "Control Variates for Quasi-Monte Carlo", *Statistical Science*, 20(1), 1-31, DOI: `10.1214/088342304000000468`.
  - Status: Verified via web search summary (full text not opened).

---

### 4. Common Reported Variants

- **Latin Supercube Sampling (LHS + QMC Hybrid for Very High Dimensions)**
  - Combines QMC point sets on low-dimensional blocks of coordinates with random Latin hypercube permutations across blocks to preserve QMC accuracy on low-order interactions while scaling to very high dimensions.
  - Source: Art B. Owen (1998), "Latin Supercube Sampling for Very High-Dimensional Simulations", *ACM Transactions on Modeling and Computer Simulation (TOMACS)*, 8(1), 71-102, DOI: `10.1145/272991.273010`.
  - Status: Verified via web search summary (full text not opened).

- **Local Antithetic Sampling with Scrambled Nets**
  - Combines local antithetic pairing with Owen-scrambled digital nets to capture antithetic variance reduction without destroying the net uniformity structure of scrambled QMC.
  - Source: Art B. Owen (2008), "Local antithetic sampling with scrambled nets", *The Annals of Statistics*, 36(5), 2319-2343, DOI: `10.1214/07-AOS548`.
  - Status: Verified via web search summary (full text not opened).

- **Median-of-Means RQMC (Recent SoTA Variant, 2022-2024)**
  - Replaces the sample mean of independent randomized QMC replicates with the sample median; achieves construction-free near-optimal rates across unspecified smoothness/weights (Goda & L'Ecuyer 2022) and super-polynomial convergence $O(n^{-c \log(n)/s})$ for analytic integrands on $[0,1]^s$ (Pan & Owen 2023, 2024).
  - Source: Takashi Goda and Pierre L'Ecuyer (2022), "Construction-free median quasi-Monte Carlo rules for function spaces with unspecified smoothness and general weights", *SIAM Journal on Scientific Computing*, 44(4), A2765-A2788, DOI: `10.1137/22M1473625` (arXiv:2201.09413); Zexin Pan and Art B. Owen (2023), "Super-polynomial accuracy of one dimensional randomized nets using the median-of-means", *Mathematics of Computation*, 92(340), 805-837 (arXiv:2111.12676); Zexin Pan and Art B. Owen (2024), "Super-polynomial accuracy of multidimensional randomized nets using the median-of-means", *Mathematics of Computation*, 93(349), 2265-2289 (arXiv:2208.05078).
  - Status: Verified via web search summary (full text not opened).

- **Control Functionals and Regularized Zero-Variance Control Variates**
  - Extends classical linear/polynomial control variates to nonparametric kernel control functionals (Oates et al. 2017) and regularized regression (lasso/ridge) for zero-variance control variates in high dimensions (South et al. 2023) to prevent overfitting as the number of basis terms grows with dimension.
  - Source: Chris J. Oates, Mark Girolami, and Nicolas Chopin (2017), "Control functionals for Monte Carlo integration", *Journal of the Royal Statistical Society: Series B*, 79(3), 695-718, DOI: `10.1111/rssb.12185` (arXiv:1410.2392); Leah F. South, Chris J. Oates, Antonietta Mira, and Christopher Drovandi (2023), "Regularized Zero-Variance Control Variates", *Bayesian Analysis*, 18(3), 865-888, DOI: `10.1214/22-BA1328` (arXiv:1811.05073).
  - Status: Verified via web search summary (full text not opened).

---

### Search Queries

1. `Genz 1984 1987 test functions high-dimensional numerical integration quasi-Monte Carlo oscillatory`
2. `Art Owen scrambled Sobol quasi-Monte Carlo effective dimension variance reduction high-dimensional integration`
3. `antithetic variates variance increase non-monotone oscillatory functions Monte Carlo failure regime`
4. `Morokoff Caflisch 1995 quasi-Monte Carlo integration benchmark comparison Sobol Halton`
5. `randomized quasi-Monte Carlo control variates high-dimensional integration 2022 2023 2024 2025 arXiv`
6. `"Control Variates for Quasi-Monte Carlo" Hickernell Lemieux Owen 2005 Statistical Science DOI`
7. `"Scrambled net variance for integrals of smooth functions" Art Owen 1997 Annals of Statistics DOI`
8. `"On dropping the first Sobol' point" Art Owen arXiv 2020 2022`
9. `"Super-polynomial accuracy" Pan Owen median randomized nets arXiv 2022 2023 2024`
10. `Stein 1987 "Large Sample Properties of Simulations Using Latin Hypercube Sampling" Technometrics additive variance reduction`
11. `Hammersley Morton 1956 "A new Monte Carlo technique: antithetic variates" Proceedings Cambridge Philosophical Society`
12. `"Latin Supercube Sampling for Very High-Dimensional Simulations" Owen 1998 ACM TOMACS DOI`
13. `"Implementation and Tests of Low-Discrepancy Sequences" Bratley Fox Niederreiter 1992 ACM TOMACS DOI`
14. `"Monte Carlo theory, methods and examples" Art Owen antithetic variates control variates chapter URL`
15. `Kaarnioja Genz test functions exact integral 2024 2025 arXiv`
16. `"Effective dimension" Wang Fang 2003 OR Caflisch Morokoff Owen 1997 quasi-Monte Carlo benchmark critique`
17. `"Quasi-Monte Carlo" "antithetic" OR "control variates" empirical comparison RMSE high-dimensional 2022 2023 2024 2025 arXiv`
18. `"Local antithetic sampling with scrambled nets" Art Owen 2008 Annals of Statistics DOI`
19. `"Constructing Sobol sequences with better two-dimensional projections" Joe Kuo 2008 SIAM DOI`
20. `"Randomized Quasi-Monte Carlo: An Introduction for Practitioners" Pierre L'Ecuyer 2018 DOI OR arXiv`
21. `"The effective dimension and quasi-Monte Carlo integration" Wang Fang 2003 Journal of Complexity DOI`
22. `"Quasi-Monte Carlo Integration" Morokoff Caflisch 1995 Journal of Computational Physics DOI`
23. `"Control functionals for Monte Carlo integration" Oates Girolami Chopin 2017 JRSS DOI OR arXiv`
24. `Genz 1984 "Testing multidimensional integration routines" AND Genz 1987 "A package for testing multiple integration subroutines" citation`
25. `"Construction-free median quasi-Monte Carlo rules" Goda L'Ecuyer 2022 arXiv DOI`
26. `"Regularized zero-variance control variates" South Oates Mira Drovandi 2023 Bayesian Analysis DOI arXiv`
27. `"Valuation of mortgage-backed securities using Brownian bridges to reduce effective dimension" Caflisch Morokoff Owen 1997 Journal of Computational Finance`
