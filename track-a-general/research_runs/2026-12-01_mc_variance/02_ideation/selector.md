```json
{
  "sota_baselines": [
    {
      "id": "BASE_1",
      "name": "Plain i.i.d. Monte Carlo (plain_mc_integrate)",
      "kind": "classical",
      "source": "src/estimator.py; Morokoff & Caflisch (1995), DOI 10.1006/jcph.1995.1209; Owen (2026), arXiv:2608.17143"
    },
    {
      "id": "BASE_2",
      "name": "Scrambled Sobol' RQMC (scipy.stats.qmc.Sobol with scramble=True and random_base2, keeping first point; single-net and R-replicate)",
      "kind": "classical",
      "source": "Owen (1997), DOI 10.1214/aos/1031594731; Joe & Kuo (2008), DOI 10.1137/070709359; Owen (2020), arXiv:2008.08051; Owen (2026), arXiv:2608.17143"
    },
    {
      "id": "BASE_3",
      "name": "Global Antithetic Variates (even-budget reflection pairs U and 1 - U)",
      "kind": "classical",
      "source": "Hammersley & Morton (1956); Owen (2013), Monte Carlo Theory, Methods and Examples, Ch. 8"
    },
    {
      "id": "BASE_4",
      "name": "Latin Hypercube Sampling (scipy.stats.qmc.LatinHypercube)",
      "kind": "classical",
      "source": "Stein (1987), Technometrics 29(2); Kucherenko, Albrecht & Saltelli (2015), arXiv:1505.02350"
    },
    {
      "id": "BASE_5",
      "name": "Scrambled Halton RQMC (scipy.stats.qmc.Halton with scramble=True)",
      "kind": "classical",
      "source": "Morokoff & Caflisch (1995), DOI 10.1006/jcph.1995.1209; Owen (2017), arXiv:1706.02808"
    },
    {
      "id": "BASE_6",
      "name": "Pointwise-OLS Control Variates (MC and RQMC using identical basis dictionary)",
      "kind": "classical",
      "source": "Hickernell, Lemieux & Owen (2005), DOI 10.1214/088342304000000468"
    }
  ],
  "selected_candidates": [
    {
      "id": "D1_B",
      "title": "Antithetic orbits coded by Reed-Muller codes (cancellation of interactions up to order t)",
      "mechanism": "Generalizes global antithetic reflection by defining the reflection-mask group G as the codewords of the first-order binary Reed-Muller code RM(1, m) of length d = 2^m (orbit size 2^(m+1) = 2d, containing the all-ones vector). Under the coordinate reflection parity decomposition f = sum_S f_S, averaging f over G removes f_S whenever the indicator vector of S is not in the dual code RM(1, m)^perp (the extended Hamming code, minimum distance 4). Thus all odd-order parity components plus all pairwise (|S| = 2) and order-3 reflection interactions cancel identically, while every point in the orbit counts against the exact n_samples budget (using M = n / (2d) independent base points). Coordinates are randomly permuted across code columns on each replicate to eliminate coordinate-ordering bias, using pure numpy.",
      "pilot_setup": "Integrands: smooth_product and oscillatory_sum at d in {8, 16, 64}; coupled Genz oscillatory cos(2*pi*w + sum c*x_i) with equal c in {pi, 2*pi, 4*pi} and phase w in {0, 1/4, 1/8} using exact closed-form integral (failure-regime check); and product integrand prod(1 + a*(u_j - 1/2)) with a in {0.5, 2} (exact integral 1) for an independent analytic variance check from the surviving dual-code terms. Budgets: n in {2^12, 2^13}, 200 replicates per RMSE, seeds 0 to 2. Baselines at identical n_samples: plain MC, global antithetic, scrambled Sobol' (full-budget random_base2), LHS, and an equal-size random sign-mask orbit control preserving complementary pairs so both retain global antithetic cancellation. Holdout: unseen values of a, unseen Genz c in {3*pi, 6*pi} and w = 3/16, and d = 32; report holdout RMSE against full-budget scrambled Sobol' alongside global antithetic.",
      "kill_if": "On the holdout integrands with real odd interactions of order 2 to 3, the RMSE is not clearly below global antithetic, or the measured variance disagrees with the code prediction by more than a factor of 2. Key falsifying control: random sign-mask orbits of the same size (preserving complementary pairs), with no code structure; if they match, the code structure is not doing the work.",
      "rank_reason": "Ranked first because it has zero tuning hyperparameters, zero basis-dictionary leakage, an independently verifiable analytic variance prediction, a sharp complementary-pair random-mask control, and cleanly maps both interaction-cancellation gains and the even-symmetry amplification failure regime."
    },
    {
      "id": "D2_A",
      "title": "Two-Scale Cross-Fitted OMP Control Variates with Replicate-Level RQMC Gain Shrinkage",
      "mechanism": "Addresses the Hickernell-Lemieux-Owen (2005) degradation of pointwise-OLS control variates under RQMC while avoiding high-dimensional overfitting. Partitions the exact power-of-two budget n = R * 2^m (e.g., R = 8 independent scrambled Sobol' nets via random_base2, keeping the first point) and applies leave-one-replicate-out (LORO) cross-fitting over an analytically zero-mean dictionary combining shifted Legendre polynomials (P_1, P_2) and trigonometric harmonics (cos(2*pi*k*u_j), sin(2*pi*k*u_j) for k in {1, 2}). For each held-out replicate r, Stage 1 runs Orthogonal Matching Pursuit (at most K = min(8, d) steps) on the (R - 1) * 2^m training points to form a 1D composite zero-mean control h^(-r)(u); Stage 2 estimates the replicate-level RQMC regression slope on the R - 1 training replicate means with empirical-Bayes shrinkage clamped to [0, 1.5], and evaluates I_r(f) - alpha^(-r) * I_r(h^(-r)) on replicate r. Strict finite-sample unbiasedness holds with zero extra evaluations of f.",
      "pilot_setup": "Integrands: smooth_product (d in {4, 16}), oscillatory_sum (d in {16, 32}), coupled Genz oscillatory cos(2*pi*w_1 + sum c_j*u_j) (d in {8, 32}, equal/permuted c_j, even and odd centered phase w_1, exact Kaarnioja integral), plus at least one out-of-dictionary holdout integrand family (such as Sobol' G-function or Genz corner-peak/product-peak) to prevent Legendre/Fourier dictionary leakage. Budgets: n in {256, 1024, 4096} with R = 8 (and sensitivity check at R = 4). Baselines at identical n_samples: plain_mc_integrate, single-net scrambled Sobol', R-replicate scrambled Sobol', global antithetic MC, LHS, plain MC + pointwise-OLS CV, and pointwise-OLS QMC-CV (same dictionary and R * 2^m Sobol' points without Stage 2 replicate shrinkage). 3 pilot seeds and 20 outer trials for stable RMSE on CPU.",
      "kill_if": "Kill if D2_A fails to beat both plain MC and naive pointwise-OLS QMC-CV on oscillatory_sum (d = 16, 32) or degrades scrambled Sobol' RMSE by more than 1.5x on smooth_product (d = 4, 16). Key falsification control: pointwise-OLS QMC-CV (same dictionary and R * 2^m Sobol' points, fitting weights directly on point-level covariance without Stage 2 replicate-level shrinkage).",
      "rank_reason": "Ranked second as a complementary RQMC control-variate candidate that directly tests whether replicate-level shrinkage prevents Hickernell-Lemieux-Owen degradation and covers additive oscillatory regimes where D1_B fails, placed behind D1_B due to noisy 7-replicate gain estimation, net-splitting overhead on smooth integrands, and dictionary overlap with oscillatory_sum requiring an out-of-dictionary holdout."
    }
  ],
  "dropped_candidates": [
    {
      "id": "D1_A",
      "title": "Budget-counted pilot choice among symmetry groups (reflection, half-shift, or both)",
      "reason": "Rejected by critic: the pilot objective uses within-orbit spread rather than orbit size times variance of the orbit mean across independent base points, which favors singleton plain MC (zero within-orbit spread) and positively correlated orbits by construction."
    },
    {
      "id": "D1_C",
      "title": "Cheap parity spectrum as a budget-counted method selector",
      "reason": "Rejected by critic: the parity diagnostic and selection rule are unspecified, parity buckets alone do not resolve QMC/LHS projection behavior, and spending part of a power-of-two budget on diagnostics breaks balanced power-of-two Sobol' design."
    },
    {
      "id": "D2_B",
      "title": "Cross-Fitted Randomized Nystrom Zero-Mean ANOVA-Sobolev Control Variates",
      "reason": "Rejected by critic: the kill criterion (2x over plain MC on nearly linear smooth_product) is too weak, gamma/d scaling makes the kernel close to additive in high dimensions (undercutting its interaction claim), and it adds three tuning knobs while largely duplicating D2_A and prior kernel control-functional methods."
    },
    {
      "id": "D2_C",
      "title": "Active-Ridge Characteristic-Function Control Variates via Gradient-Free Sliced Inverse Regression",
      "reason": "Rejected by critic: its core premise is false because reflection symmetry forces E[u | f] = (1/2) * 1 in every SIR slice for even-phase ridge functions (the headline oscillatory failure regime), while monotone/odd regimes need an OLS-direction control that is absent, kill_if leaves phase unspecified, and the dictionary hard-codes target functional forms."
    }
  ]
}
```
