SUMMARY: Scrambled Sobol is the strongest baseline to beat in the literature I checked. I found no published RMSE ranking for the plan’s exact integrands and budget. The most informative test is to vary reflection phase and dimension independently. The same oscillatory family can make global antithetic sampling exact or make it worse than plain Monte Carlo. [Owen, *Local Antithetic Sampling with Scrambled Nets*](https://doi.org/10.1214/07-AOS548), [Kaarnioja, *Explicit Solutions of Genz Test Integrals*](https://doi.org/10.1016/j.aml.2024.109444)

DISCOVERY:

**Classical baselines and reported errors**

- **Opened and verified.** Morokoff and Caflisch compared Sobol with the theoretical plain-MC RMSE on analytic monotone product integrals in dimensions 5, 10, 20, and 30, using 50 runs and 1,000–30,000 evaluations per estimate. Their Sobol runs used successive sequence blocks. In Table III, at 32,768 evaluations in dimension 6, Sobol versus plain-MC RMS error was **0.00094 vs. 0.00609** for a cube indicator and **0.015 vs. 0.033** for a cone indicator. [Morokoff and Caflisch (1995), *Quasi-Monte Carlo Integration*, §2.2 and Table III, DOI 10.1006/jcph.1995.1209](https://www.math.ucla.edu/~caflisch/Pubs/Pubs1995-1999/morokoffQMCIntJCP1995.pdf#page=9)
- **Opened and verified.** Owen found that dropping the first Sobol point can increase scrambled-rule error by a factor proportional to \(\sqrt n\). For the SciPy baseline, use an independent LMS+shift scramble per replicate and, where the budget grid is selectable, intact power-of-two prefixes via `random_base2`. [Owen (2021 revision), *On Dropping the First Sobol’ Point*, arXiv:2008.08051](https://arxiv.org/abs/2008.08051), [SciPy Sobol documentation, Notes and Warning](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.Sobol.html)

**Benchmark families and evaluation pitfalls**

- **Opened and verified.** The Genz suite covers oscillatory, product-peak, corner-peak, Gaussian, continuous, and discontinuous integrands. Kaarnioja supplies analytic references and flags bias from using a high-budget numerical estimate as ground truth. Morokoff and Caflisch also note that product-only tests have limited generality and that axis-aligned cube indicators favor point sets designed around rectangular discrepancy. [Kaarnioja (2025), *Explicit Solutions of Genz Test Integrals*, Introduction and §2](https://doi.org/10.1016/j.aml.2024.109444), [Morokoff and Caflisch (1995), §§2.2 and 2.5](https://www.math.ucla.edu/~caflisch/Pubs/Pubs1995-1999/morokoffQMCIntJCP1995.pdf)
- **Unverified original.** Alan Genz’s *Testing Multidimensional Integration Routines* (1984) was inaccessible at the publisher. The family definitions above were checked in Kaarnioja’s paper. [Genz (1984), ACM record](https://dl.acm.org/doi/abs/10.5555/2837.2842)
- **Opened and verified, preprint.** On a 128-dimensional weighted product, reversing coordinate order removed linearly scrambled Sobol’s lead. The smooth comparison used absolute-error boxplots. On the nonsmooth examples, all median RQMC variants beat MC in RMSE. Each estimate had the same total evaluation budget, with 15 scrambled blocks per RQMC median and 448 independent estimates per RMSE. [Ye, Zhu, and Pan (2026), *Robust High-Dimensional Integration Using Medians of Coarsely Scrambled Sobol’ Sequences*, §4, arXiv:2609.05979](https://arxiv.org/html/2609.05979v1#S4)

**Related methods and published variants**

- **Opened and verified.** Global reflection helps nearly antisymmetric integrands and can hurt others. Local reflection and box folding are established variants. On Owen’s smooth bivariate Faure example, box-reflected linear scrambling approached an \(n^{-2}\) RMSE slope versus roughly \(n^{-3/2}\) without reflection, using 300 independent replicates. Some reflection curves showed plateaus and reversals. [Owen (2008), *Local Antithetic Sampling with Scrambled Nets*, §4 and Fig. 2, DOI 10.1214/07-AOS548](https://doi.org/10.1214/07-AOS548)
- **Opened and verified.** Sampling-specific control coefficients are an established variant. On a bivariate example, the best coefficients reduced the asymptotic variance by factors of 84.2 for IID MC, 24.7 for stratification, and 4.98 for scrambled nets. These are variance ratios from the asymptotic formulas. [Hickernell, Lemieux, and Owen (2005), *Control Variates for Quasi-Monte Carlo*, Table 1, DOI 10.1214/088342304000000468](https://artowen.su.domains/reports/qmccv.pdf#page=26)
- **Opened and verified.** VEGAS+ adds adaptive stratification to importance sampling and explores mixed stratification and hybrid methods. Full per-axis stratification needed about \(1.3\times10^8\) evaluations per iteration to activate in dimension 25 under the paper’s allocation rule, making that variant a poor fit for the planned CPU budget. [Lepage (2021), *Adaptive Multidimensional Integration: VEGAS Enhanced*, §3.3, arXiv:2009.05112](https://arxiv.org/pdf/2009.05112#page=13)

NEXT: For the oscillatory holdout, vary centered phase and frequency at the same dimension, then repeat across dimensions. From the Genz cosine formula, global reflection preserves the cosine component and cancels the sine component. Pure cosine therefore duplicates each pair’s value and doubles variance versus IID MC at the same even evaluation budget. Pure sine gives exact cancellation in exact arithmetic. Include intermediate phases and report pair covariance alongside RMSE. This is a derivation from the cited formulas. [Kaarnioja (2025), §2](https://doi.org/10.1016/j.aml.2024.109444), [Owen (2008), §1](https://doi.org/10.1214/07-AOS548)

No files were changed and no experiments were run. The published results provide comparison points for the planned holdout.

### 검색어

```text
Genz 1984 testing multidimensional integration routines six families oscillatory product peak difficulty dimension pdf
Owen 1997 Monte Carlo variance scrambled net quadrature smooth integrands numerical examples RMSE Genz Sobol Pdf
randomized quasi Monte Carlo Genz test functions Sobol RMSE high dimensions benchmark comparison oscillatory numerical experiments
antithetic variates oscillatory function positive covariance Monte Carlo integration Hammersley Morton 1956 randomized quasi Monte Carlo antithetic Owen local antithetic
Alan Genz testing multidimensional integration routines 1984 1987 testpack pdf
Morokoff Caflisch quasi Monte Carlo integration 1995 effective dimension separable Gaussian accuracy pdf
randomized quasi Monte Carlo empirical comparison root mean square error Genz functions Sobol numerical integration randomized lattice Genz RMSE
Hammersley Morton A new Monte Carlo technique antithetic variates 1956 pdf Cambridge
"testing multidimensional integration routines" "Genz" pdf original 1984
Hickernell Lemieux Owen control variates quasi Monte Carlo full pdf numerical examples table
Caflisch Morokoff Owen valuation mortgage backed securities effective dimension QMC 1997 pdf
Genz test functions benchmarking integration weak difficulty coefficient critique integration multidimensional separable Vegas Cuba Hahn
Caflisch Morokoff Owen 1997 valuation mortgage backed securities using Brownian bridges effective dimension original 360 pdf
Alan Genz A package for testing multiple integration subroutines 1987 springer pdf DOI
Haber modified Monte Carlo quadrature II 1967 stratified antithetic numerical integration pdf
Genz A package for testing multiple integration subroutines Springer Genz 337 340
Lepage Adaptive multidimensional integration VEGAS enhanced 2021 Genz test integration adaptive stratified sampling RMSE
Caflisch Morokoff Owen 10.21314/JCF.1997.005 valuation effective dimension author pdf
```