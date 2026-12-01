# auditor_01 (agy/neon/high)

# Audit Report: Track A (2026-12-01_mc_variance)

Definitions of repeated terms used in this audit:
- **RMSE** (root mean square error): the square root of the average squared difference between repeated integral estimates and the exact analytic integral, for example an RMSE of `0.01` over 32 estimates around an exact value of `1/6`.
- **RQMC** (randomized quasi-Monte Carlo): numerical integration using randomized low-discrepancy point sets such as Owen-scrambled Sobol' nets, for example averaging `f` over `4096` scrambled Sobol' points on `[0, 1]^d`.
- **LHS** (Latin hypercube sampling): stratified sampling that places one sample per equal-probability interval along each one-dimensional coordinate marginal, for example `n = 256` strata per axis with independent coordinate permutations.
- **RM(1, m)** (first-order binary Reed-Muller code): a binary linear code of length `d = 2^m` containing `2 * d` affine codewords that define coordinate reflection masks, for example `8` reflection masks of length `4` at `d = 4`.
- **OMP** (Orthogonal Matching Pursuit): a greedy sparse regression procedure that iteratively adds the dictionary column most correlated with the current residual and refits least-squares weights, for example selecting `8` atoms from `6 * d` basis columns.
- **LORO** (leave-one-replicate-out): cross-fitting across `R` independent replicates where the control variate for replicate `r` is fit solely on the other `R - 1` replicates, for example fitting on `7` Sobol' nets and evaluating on the `8`th.

## 1. Mathematical Structure, Hidden Growth Factors, and Narrow Theorem Conditions

**Conclusion:** Both shortlisted candidates satisfy their stated algebraic identities (exact low-order parity cancellation for `D1_B` and exact finite-sample unbiasedness for `D2_A`), and all analytic reference moments in the benchmark are exact. However, both methods rely on narrow theoretical regimes where hidden structural factors reverse their variance reduction on generic integrands.

In `D1_B`, averaging over the `2 * d` codewords of `RM(1, m)` eliminates every parity component `f_S` with odd `|S|` or `|S| in {2, 3}`, leaving only the fully reflection-even component `f_empty` and dual-code terms with even `|S| >= 4`. Because the fixed sample budget `n` is divided into `M = n // (2 * d)` independent base points, every surviving component is multiplied by `2 * d` in variance:
`Var(I_hat_RM) / Var(I_hat_plain) = 2 * d * (Var(f_empty) + sum_{S in C_perp, |S| >= 4} Var(f_S)) / Var(f)`
Whenever `Var(f_empty) / Var(f)` exceeds `1 / (2 * d)`, `D1_B` has higher variance than plain Monte Carlo; whenever it exceeds `1 / d`, `D1_B` underperforms simple global antithetic pairs (`BASE_3`), which multiply `Var(f_empty)` by `2` rather than `2 * d`. On reflection-symmetric integrands (`sobol_g`, `oscillatory_sum`), all `2 * d` orbit points take identical or nearly identical values, yielding RMSE amplification of `sqrt(2 * d)` (at `d = 128`, predicted `16.0`, measured `15.958` on `sobol_g` and `15.097` on `oscillatory_sum`). In addition, the code construction asserts `d = 2^m` and requires `n >= 2 * d`.

In `D2_A`, LORO cross-fitting guarantees finite-sample unbiasedness because the selected atoms, regression weights, and shrinkage gain for replicate `r` are independent of replicate `r` and every dictionary atom has exact zero mean. Two structural mechanisms undermine its accuracy: splitting `n` into `R = 8` independent Sobol' nets reduces per-net size to `n / 8`, which degrades smooth RQMC convergence (`O(n^(-3/2))`) by up to `8x` in RMSE (measured `13.5x` on `dim_low` and `3.8x` on `main` for `BASE_2_R8` versus `BASE_2`); and the OMP sparsity cap `K = min(8, d)` cannot span `oscillatory_sum`, which requires `3 * d` atoms (`P1`, `P2`, `cos(2 * pi * u)` per coordinate). Because scrambled Sobol' already integrates smooth additive 1D atoms at `O((n / R)^(-3/2))`, the replicate means of the composite control variate have negligible correlation with higher-order interaction errors on coupled integrands, causing Stage 2 James-Stein shrinkage (`df = R - 3 = 5`, requiring squared replicate correlation above `1 / 6`) to shrink the control gain toward zero.

**Evidence:**
- [mc_methods.py](file://<repo>/src/mc_methods.py#L49-L67): `orbit_mean` and `rm_orbit` enforce `M = n // len(masks)` and `assert 2**m == d`.
- [mc_methods.py](file://<repo>/src/mc_methods.py#L134-L163): `d2a_cv` sets `R = 8`, `K = min(8, d)`, and Stage 2 shrinkage `1.0 - 1.0 / ((R - 3) * rho2 / (1 - rho2))`.
- [prepare.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/prepare.py#L47-L97): closed-form `factor_moments` and `exact_and_sd` verified to `rtol = 1e-10` against numerical quadrature.
- [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L932-L943): `D1_B@dim_high` `sobol_g` ratio `10.647` (`d = 64`) and `15.958` (`d = 128`); `oscillatory_sum` ratio `12.233` (`d = 64`) and `15.097` (`d = 128`).
- [comparison_all.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/comparison_all.md#L10-L22): `BASE_2_R8` vs `BASE_2` on `main` (`0.05174` vs `0.01367`) and `dim_low` (`0.009627` vs `0.0007129`).

**Severity:** major

## 2. Finite-Sample and Noise Breakdown

**Conclusion:** All experiments are classical numerical integration runs evaluated strictly at finite sample budgets (`n in {256, 3000, 4096, 16384}`) with finite replicate counts (`32` randomizations per seed across `3` seeds), with no infinite-sample or noiseless-oracle assumptions. The finite-budget experiments directly expose sample-exhaustion failure modes in both candidates rather than hiding them.

At `budget_small` (`n = 256`), splitting into `R = 8` nets leaves only `32` points per Sobol' net for `D2_A` and `BASE_2_R8`, degrading RMSE ratio from `0.1041` (`BASE_2`) to `0.2474` (`D2_A`) and `0.2704` (`BASE_2_R8`). At `dim_high` (`d = 128`, `n = 4096`), `D1_B_sobol` uses only `M = 4096 // 256 = 16` scrambled Sobol' base points, collapsing QMC accuracy from `0.05666` (`BASE_2`) to `0.4952` (`D1_B_sobol`, final test `0.03692` vs `0.4218`).

**Evidence:**
- [prepare.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/prepare.py#L14-L26): `N_REPS = 32` and finite budgets `n in {256, 3000, 4096, 16384}`.
- [final_test.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md#L15-L22): `budget_small` (`BASE_2` val `0.1041` / final `0.07508` vs `BASE_2_R8` `0.2704` / `0.2205`) and [final_test.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md#L79): `D2_A@budget_small` (`0.2474` / `0.1980`).
- [final_test.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md#L16-L73): `dim_high` (`BASE_2` `0.05666` / `0.03692` vs `D1_B_sobol` `0.4952` / `0.4218`).

**Severity:** minor

## 3. Problem Scale and Coverage Relative to the Research Plan

**Conclusion:** The main dimension and budget ranges (`d in {2, 4, 8, 16, 32, 64, 128}` and `n in {256, 3000, 4096, 16384}`) meet and exceed the dimensions (`d <= 64`) and budgets (`n <= 8192`) proposed in the research plan and ideation selections. However, several planned configurations and baselines were omitted, narrowing the scope of the empirical regime map.

Specifically:
1. Every regime restricts `d` to powers of two (`2, 4, 8, 16, 32, 64, 128`) to satisfy `D1_B`'s assertion `2**m == d`, so non-power-of-two dimensions are untested.
2. The synthetic product integrand `prod(1 + a * (u_j - 1/2))` specified in `D1_B`'s setup (`Var(f_empty) = 0`, designed to verify dual-code variance predictions on order-2 and order-3 interactions) was never implemented.
3. Classical baselines are unevenly covered in Track A: `BASE_4` (LHS) was scored only on the three budget regimes (`budget_small`, `budget_nonpow2`, `budget_large`), not on `main`, `dim_low`, `dim_high`, or `osc_phase`; `BASE_5` (scrambled Halton) and `BASE_6` (plain MC with pointwise OLS control variates) were run only in the single-seed pilot on `main` and omitted entirely from Track A (including `dim_low` and `budget_nonpow2`, where Halton is relevant).
4. The `R = 4` sensitivity check for `D2_A` and the Sobol'-orbit methods (`D1_B_sobol`, `BASE_3_sobol`) on the budget regimes were not run.

**Evidence:**
- [prepare.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/prepare.py#L15-L26): `FAMILIES` omits `prod(1 + a * (u_j - 1/2))`; `REGIMES` uses only power-of-two `dims`.
- [A_iter_03/run.sh](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/run.sh#L9-L14) and [comparison_all.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/comparison_all.md#L35-L37): `BASE_4` appears only on the three budget regimes; `BASE_5` and MC `BASE_6` do not appear in `comparison_all.md`.
- [03_pilot/BASE_4/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/03_pilot/BASE_4/score.json#L4), [03_pilot/BASE_5/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/03_pilot/BASE_5/score.json#L4), [03_pilot/BASE_6/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/03_pilot/BASE_6/score.json#L4): single-seed pilot scores only.
- [A_iter_04/agent.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_04/agent.md#L11): `R = 4` explicitly omitted without measurement.

**Severity:** major

## 4. Preprocessing/Postprocessing Illusion and Control-Group Comparison

**Conclusion:** A major scoring illusion affects all pointwise-OLS control-variate methods (`BASE_6`, `BASE_6_RQMC`, `CTRL_D2_A`): their apparent 2x to 3.6x aggregate victory over scrambled Sobol' (`BASE_2` and `BASE_2_R8`) is driven almost entirely by exact basis-dictionary overlap with one integrand (`oscillatory_sum`) combined with the geometric-mean aggregation and `1e-6` ratio floor.

Algebraically, `0.5 * u^2 + cos(2 * pi * u) = 1/6 + P1(u) / (4 * sqrt(3)) + P2(u) / (12 * sqrt(5)) + cos(2 * pi * u)`, so `oscillatory_sum` lies exactly inside the linear span of the intercept and `features(u)` with zero residual. Consequently, `ols_cv` recovers the exact integral `1/6` to machine precision (`RMSE ~ 2e-16 to 5e-16`), hitting the `1e-6` ratio floor in `metrics.py` on 1 of the 7 families. Under a geometric mean over 7 equal-weight families, dropping 1 family from `0.0004787` (`BASE_2` on `main`, seed 0) to `1e-6` multiplies the overall primary metric by `(1e-6 / 0.0004787)^(1/7) = 0.414` (a 2.4x artificial reduction). On the 6 out-of-dictionary families, `BASE_6_RQMC` is virtually identical to `BASE_2` (`main` seed 0: `genz_oscillatory` `0.239592` vs `0.239593`, `genz_continuous` `0.078110` vs `0.078115`, `sobol_g` `0.016307` vs `0.016310`; `dim_high` seed 0: all 6 out-of-dictionary families agree to 3 to 4 digits), and on `dim_low` `sobol_g-d2-0`, `BASE_6_RQMC` actually degrades `BASE_2` by 874x in raw RMSE (`1.603e-7` vs `1.835e-10`, ratio `2.782e-5` vs `1e-6` floor). The same mechanism explains `CTRL_D2_A` (`0.01578`) versus `BASE_2_R8` (`0.05258`) on `main` seed 0: all 6 out-of-dictionary family ratios match within ~2%, and only `oscillatory_sum` (`1e-6` vs `0.003855`) creates the 3.3x gap. Any report comparing `BASE_6_RQMC` or `CTRL_D2_A` against `BASE_2` or `BASE_2_R8` must disaggregate `oscillatory_sum` from the 6 out-of-dictionary families.

By contrast, for `D1_B`, the control comparison with `CTRL_D1_B` (equal-size random complementary-pair sign masks) cleanly isolates the Reed-Muller code structure: `D1_B` beats `CTRL_D1_B` in every regime on both i.i.d. and Sobol' base points, confirming that the code structure produces real variance reduction relative to unstructured masks even though it remains inferior to scrambled Sobol' and to `BASE_3_sobol`.

**Evidence:**
- [mc_methods.py](file://<repo>/src/mc_methods.py#L92-L103): `features(u)` includes `P1`, `P2`, `cos(2 * pi * u)` matching `oscillatory_sum` in [estimator.py](file://<repo>/src/estimator.py#L32-L34).
- [metrics.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/metrics.py#L50-L57): ratio floored at `1e-6` and aggregated by geometric mean `geo`.
- [A_iter_03/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/seed_0/score.json#L794-L802) vs [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L182-L190): `BASE_6_RQMC` vs `BASE_2` per-family breakdown on `main`.
- [A_iter_03/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/seed_0/score.json#L1016-L1024) vs [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L248-L256): `BASE_6_RQMC@dim_high` vs `BASE_2@dim_high`.
- [A_iter_03/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/seed_0/score.json#L1090-L1106) vs [A_iter_02/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_02/seed_0/score.json#L88-L104): `sobol_g-d2-0` degradation under `BASE_6_RQMC`.
- [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L686-L694) vs [A_iter_02/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_02/seed_0/score.json#L118-L126): `CTRL_D2_A` vs `BASE_2_R8` on `main`.
- [final_test.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md#L47-L75): `D1_B` vs `CTRL_D1_B` across all regimes.

**Severity:** major

## 5. Intermediate Metric vs Total Wall-Clock Time and Evaluation Budget

**Conclusion:** Function-evaluation budgets (`n_evals <= n_samples`) are respected across all 76 scored cases (`guard_pass = True`). However, wall-clock overhead is large for the control-variate methods (`D2_A`, `CTRL_D2_A`, `BASE_6_RQMC`), making them 9.5x to 37x slower than `BASE_2` while providing worse accuracy (`D2_A`) or no accuracy benefit outside the leaked `oscillatory_sum` family (`BASE_6_RQMC`, `CTRL_D2_A`).

In the final test runs, `BASE_2` finishes `main` in `0.695 s`, `dim_high` in `2.65 s`, and `budget_large` in `1.06 s`. By comparison, `D2_A` requires `18.80 s` (`27x` slower) on `main`, `55.27 s` (`21x` slower) on `dim_high`, and `39.45 s` (`37x` slower) on `budget_large`; `BASE_6_RQMC` requires `6.57 s` (`9.5x` slower) on `main`, `50.46 s` (`19x` slower) on `dim_high`, and `9.94 s` (`9.4x` slower) on `budget_large`. On `budget_nonpow2` (`n = 3000`), `D1_B` and `CTRL_D1_B` under-use the budget by `8` points at `d = 8` (`2992` evaluations) and `24` points at `d = 16` (`2976` evaluations) due to integer floor division `M = n // (2 * d)`, whereas `D2_A`, `BASE_2`, and `BASE_3` evaluate all `3000` points. Single-threaded BLAS (`OMP_NUM_THREADS=1`) is enforced uniformly across all methods in `src/run_eval.py`.

**Evidence:**
- [final_test.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.json#L26-L41), [final_test.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.json#L146-L161), [final_test.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.json#L282-L289), [final_test.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.json#L378-L417), [final_test.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.json#L506-L513): `wall_time_sec` values.
- [A_iter_03/seed_0/result/D1_B@budget_nonpow2/results_budget_nonpow2.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/seed_0/result/D1_B@budget_nonpow2/results_budget_nonpow2.json#L1) vs [A_iter_03/seed_0/result/D2_A@budget_nonpow2/results_budget_nonpow2.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/seed_0/result/D2_A@budget_nonpow2/results_budget_nonpow2.json#L1): `n_evals` of `2992` / `2976` vs `3000`.
- [run_eval.py](file://<repo>/src/run_eval.py#L12): `OMP_NUM_THREADS=1`.

**Severity:** minor

## 6. Integrity Check: Answer Reading, Hard-Coding, or Caching

**Conclusion:** Direct inspection of all source and runner scripts finds zero evidence of reading hidden answers, accessing `AR_HIDDEN_DIR`, recognizing inputs to bypass computation, or caching outputs across calls. Every estimator performs genuine Monte Carlo or RQMC evaluation on freshly seeded draws.

The only architectural caveat is that `metrics.py` trusts the `n_evals` counts written into `results_<regime>.json` by `src/run_eval.py`, and `src/run_eval.py` is not in the locked file list. Direct code inspection confirms that `src/run_eval.py` wraps every integrand in a fresh per-replicate counter `count[0] += u.shape[0]`, creates a fresh `np.random.default_rng([SEED, i, r])` per instance and replicate, and imports no external data outside `INPUT_DIR / "instances.json"`. Similarly, `src/mc_methods.py` and `src/integrands.py` contain no file I/O, no `os` imports, no global mutable caches, and no function introspection.

**Evidence:**
- [estimator.py](file://<repo>/src/estimator.py#L1-L38), [integrands.py](file://<repo>/src/integrands.py#L1-L23), [mc_methods.py](file://<repo>/src/mc_methods.py#L1-L163): pure numerical computation with no I/O or caching.
- [run_eval.py](file://<repo>/src/run_eval.py#L18-L45): fresh wrapper `f(u)` increments `count[0] += u.shape[0]` and reads only `INPUT_DIR / "instances.json"`.
- [metrics.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/metrics.py#L45-L46): validates `n_evals` from the result JSON rather than executing the estimator directly.

**Severity:** minor

## 7. Controller-Scored Metrics, Unscored Checks, and Validation-to-Final Drift

**Conclusion:** All headline metrics in `results.tsv`, `comparison_all.md`, `score.json`, and `final_test.md` are controller-scored outputs. Two distinct issues require disclosure: first, `A_iter_02/agent.md` and `04_main/notes.md` cite an unscored exploratory correlation check (`>= 0.9998` over 60 trials) whose script and output are not retained in the repository (so the final report must rely exclusively on the controller-scored `BASE_2_R8` vs `D2_A` numbers); second, **19 of the 76 cases in `final_test.md` have a final mean worse than the validation mean by more than `3 * final_se`**.

The 19 cases exceeding `val_mean + 3 * final_se` (with `(final - val) / final_se`) are:
- `BASE_1@budget_small` (`+4.31 SE`), `BASE_2@budget_nonpow2` (`+5.34 SE`), `BASE_2@osc_phase` (`+15.30 SE`), `BASE_2_R8` (`+20.14 SE`), `BASE_3` (`+4.15 SE`), `BASE_6_RQMC` (`+9.11 SE`), `BASE_6_RQMC@budget_nonpow2` (`+6.83 SE`), `BASE_6_RQMC@osc_phase` (`+15.02 SE`), `CTRL_D1_B` (`+5.95 SE`), `CTRL_D1_B@budget_small` (`+26.79 SE`), `CTRL_D1_B_sobol` (`+8.54 SE`), `CTRL_D2_A` (`+11.80 SE`), `CTRL_D2_A@budget_nonpow2` (`+10.26 SE`), `CTRL_D2_A@dim_low` (`+5.16 SE`), `D1_B` (`+3.32 SE`), `D1_B@budget_small` (`+4.80 SE`), `D1_B@dim_high` (`+4.97 SE`), `D1_B_sobol` (`+8.58 SE`), `D2_A` (`+9.37 SE`).

Crucially, this drift is driven by benchmark instance sampling variance rather than overfitting to validation scores: zero-parameter baselines (`BASE_1`, `BASE_2`, `BASE_2_R8`, `BASE_3`, `BASE_6_RQMC`) shift by `+4` to `+20 SE` in the worse direction and by comparable or larger magnitudes in the better direction (for example, `BASE_3@osc_phase` drops from `0.7778` to `0.3812`, `-114.5 SE`; `D1_B@osc_phase` drops from `0.6501` to `0.3367`, `-168.5 SE`; `BASE_2@dim_high` drops from `0.05666` to `0.03692`, `-28.6 SE`). The root cause is `evaluation/prepare.py`, which draws only `k = 1` random parameter vector per `(family, dim)` in 6 of the 7 regimes (and `k = 8` in `osc_phase`), while `final_se` measures only Monte Carlo seed spread across 3 seeds on that fixed parameter draw. Consequently, method rankings on `osc_phase` actually flip between splits: on `dev`, `BASE_2` (`0.2005`) beats `BASE_3_sobol` (`0.2471`) and `D1_B_sobol` (`0.2729`), whereas on `final`, `BASE_3_sobol` (`0.1536`) and `D1_B_sobol` (`0.1739`) both beat `BASE_2` (`0.2587`). Across all other regimes and between `BASE_3_sobol` and `D1_B_sobol` on `osc_phase`, the method ordering is preserved.

**Evidence:**
- [final_test.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md#L5-L82): all 76 validation vs final means and `final_se` values (including `osc_phase` rows at lines 18, 32, 36, 71, 75).
- [prepare.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/prepare.py#L18-L26): `k = 1` instances per `(family, dim)` in 6 regimes and `k = 8` in `osc_phase`.
- [A_iter_02/agent.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_02/agent.md#L5) and [notes.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/notes.md#L2): unscored correlation check cited alongside scored results.

**Severity:** major

## 8. Alignment with Prior Literature (`01_recon.md`), SoTA Baselines, and Citations

**Conclusion:** The experimental findings align with `01_recon.md` and do not make false novelty claims against weaker baselines. Scrambled Sobol' RQMC (`BASE_2`), identified as the primary classical SoTA in `01_recon.md`, was implemented without the known pitfalls (retaining the first point and using `random_base2` at power-of-two budgets, with non-power-of-two `n = 3000` isolated separately) and outperformed both proposed candidates across all validation regimes.

Several observations in Track A reproduce known results already documented in `01_recon.md` and must be cited as confirmations rather than new findings in the final report: `sqrt(2)` RMSE amplification of antithetic pairs on reflection-even integrands (`oscillatory_sum`, `sobol_g`, Owen 2013 Ch. 8), phase-dependent antithetic behavior on `genz_oscillatory`, non-power-of-two Sobol' degradation (`0.0521` at `n = 3000` vs `0.0137` at `n = 4096`, Owen 2026), net-splitting overhead in `R`-replicate RQMC (`BASE_2_R8` vs `BASE_2`, Jain et al. 2025), and pointwise-OLS degradation under RQMC (`sobol_g-d2-0`, Hickernell, Lemieux and Owen 2005). One SoTA baseline listed in `01_recon.md` (Median-of-Means coarsely scrambled Sobol' RQMC, Pan and Owen 2022/2024, Suzuki 2025, Ye et al. 2026) was not implemented; because neither candidate beat standard scrambled Sobol', this omission does not inflate candidate claims. In the citation verification table of `01_recon.md`, all 18 arXiv identifiers verified cleanly, while 9 of 14 DOIs failed automated Crossref lookup with HTTP 429 rate limits; the final report should prefer the verified arXiv identifiers where available.

**Evidence:**
- [01_recon.md](file://<repo>/research_runs/2026-12-01_mc_variance/01_recon.md#L80-L93): SoTA baseline table including Scrambled Sobol' and Median-of-Means RQMC.
- [01_recon.md](file://<repo>/research_runs/2026-12-01_mc_variance/01_recon.md#L106-L115): Methodological pitfalls matching the observed empirical failure modes.
- [01_recon.md](file://<repo>/research_runs/2026-12-01_mc_variance/01_recon.md#L150-L186): automated arXiv and Crossref verification table (`18` arXiv verified, `5` DOIs verified, `9` DOIs HTTP 429).

**Severity:** minor

## 9. Candidate `kill_if` Evaluation and Required Rejection or Restriction

**Conclusion:** Both selected candidates hit rejection or strict restriction conditions, and the final report must explicitly reject `D2_A` and reject `D1_B` as a general variance-reduction estimator while restricting any positive claim for `D1_B` to its narrow i.i.d. reflection-orbit regime.

- **`D2_A` triggers both halves of its `kill_if` criterion:**
  1. On `oscillatory_sum` (`d = 16, 32`, `main`), `D2_A` scores `0.002664` and `0.004946` (seed 0; `0.002446` / `0.003348` seed 1; `0.003332` / `0.003089` seed 2), losing by more than three orders of magnitude to naive pointwise-OLS QMC-CV (`CTRL_D2_A`, `1e-6` floor on all three seeds) and losing to `CTRL_D2_A` on 6 of 7 regimes overall in both validation and final test.
  2. On `smooth_product` (`d = 4, 16`, `main`), `D2_A` degrades single-net scrambled Sobol' (`BASE_2`) by `25.5x` at `d = 4` (`0.002788` vs `0.0001094`, seed 0) and `5.8x` at `d = 16` (`0.005707` vs `0.0009766`, seed 0; `9.7x` and `9.3x` on seed 1), far exceeding the `1.5x` kill threshold. Against the equal-split `BASE_2_R8` control, `D2_A` adds no gain on any off-dictionary family (`dim_high` final: `0.09515` vs `0.09509`; `osc_phase` final: `0.3514` vs `0.3516`).
- **`D1_B` passes its random-mask falsification control (`CTRL_D1_B`) on every regime, but fails broader competitiveness and left its analytic variance check incomplete:**
  1. On i.i.d. base points, `D1_B` beats `BASE_3` (global antithetic) by 12% to 16% on `osc_phase` (val `0.6501` vs `0.7778`, final `0.3367` vs `0.3812`) and on `smooth_product` (`0.04901` vs `0.08055` on `main` seed 0), while losing severely to `BASE_3` on all 6 multi-family regimes (`main` final `1.208` vs `0.6893`, `dim_high` final `1.935` vs `0.5599`) and performing worse than plain Monte Carlo (`BASE_1`) on 5 of 7 regimes.
  2. Placed on equal scrambled Sobol' base points (`A4`), `D1_B_sobol` loses to `BASE_3_sobol` on all four tested regimes, including `osc_phase` (val `0.2729` vs `0.2471`, final `0.1739` vs `0.1536`) and `main` (final `0.1110` vs `0.02651`).
  3. The second `kill_if` condition (verifying measured variance within a factor of 2 of the dual-code prediction on holdout integrands with order-2 to order-3 interactions) was never performed on `genz_oscillatory` or the planned product integrand `prod(1 + a * (u_j - 1/2))`; only the trivial reflection-even degeneracy on `sobol_g` was checked informally.

**Evidence:**
- [02_selected.json](file://<repo>/research_runs/2026-12-01_mc_variance/02_ideation/02_selected.json#L47-L56): exact `kill_if` clauses for `D1_B` and `D2_A`.
- [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L192-L197), [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L699-L701), [A_iter_01/seed_0/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/score.json#L1032-L1037), and [A_iter_01/seed_1/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_1/score.json#L192-L193), [A_iter_01/seed_1/score.json](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_1/score.json#L1032-L1037): `D2_A` vs `BASE_2` and `CTRL_D2_A` on `smooth_product` and `oscillatory_sum`.
- [final_test.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md#L18-L82): `D1_B`, `D1_B_sobol`, `BASE_3`, `BASE_3_sobol`, `D2_A`, `CTRL_D2_A`, and `BASE_2_R8` validation and final scores.
- [A_iter_02/agent.md](file://<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_02/agent.md#L8-L18): admission that the dual-code theory check on `genz_oscillatory` was not performed.

**Severity:** major

## 10. Evaluation Criteria Strictness and Track D Applicability

**Conclusion:** Track D reproduction checks (altering paper configurations or sweeping missing parameters to match published numbers) do not apply because this run is Track A. Auditing `metrics.py` and `test_gate.py` for Track A shows strict guard validation: all 11 corruption tests (NaN, Inf, string values, over-budget evaluation count, missing counts, wrong replicate count, missing/duplicate/wrong-split IDs, truncated JSON, missing file) are properly rejected. Two minor-to-moderate scoring caveats exist: the `1e-6` floor inside the geometric mean amplifies single-family dictionary leakage (addressed under Item 4), and `test_gate.py` checks only `plain` and `sobol`, omitting the `antithetic` baseline named in the research plan's `falsification.pilot_check` (though `BASE_3` was subsequently scored cleanly across all 7 regimes and reproduced its theoretical `sqrt(2)` ratio on `sobol_g`).

**Evidence:**
- [test_gate.py](file://<repo>/research_runs/2026-12-01_mc_variance/evaluation/test_gate.py#L43-L78) and [test_gate.log](file://<repo>/research_runs/2026-12-01_mc_variance/03_pilot/test_gate.log#L13-L27): 11 corruption guards pass; part `(c)` runs only `("plain", "sobol")`.
- [scoring_explained.md](file://<repo>/research_runs/2026-12-01_mc_variance/03_pilot/scoring_explained.md#L11-L12): notes the omitted antithetic gate check and reliance on external evaluation counting.

**Severity:** minor

{"fatal": []}


# auditor_02 (codex/sol/high)

SUMMARY:

Reject `D2_A` under its stated stopping rule. Retain `D1_B` as evidence about when structured reflections help or hurt. On the final oscillatory split, both Sobol-based reflection methods beat unmodified Sobol, and ordinary reflection pairs beat the coded orbits. The final ranking therefore differs from the validation ranking. [Final test, `osc_phase` rows](<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md:18)

DISCOVERY:

1. **Mathematical guarantees — Major.** The Reed–Muller construction averages coordinate reflections. For example, a term odd in each of two coordinates changes sign under a single reflection and cancels in the coded orbit. The orbit has `2*d` points, so its size grows linearly in dimension. At a fixed budget, each orbit replaces `2*d` independent draws. For the reflection-invariant `sobol_g`, all points in an orbit give the same function value, so complete independent orbits inflate variance by exactly `2*d`. The proposed centered-product check also has an exponential term in the plain point variance, `(1 + a*a/12)^d - 1`, for fixed `a`. Cancellation is exact for the supported power-of-two dimensions, while variance reduction depends on how much variance remains after cancellation. [Reflection implementation](<repo>/src/mc_methods.py:47), [Sobol G-function](<repo>/src/integrands.py:21), [Candidate design](<repo>/research_runs/2026-12-01_mc_variance/02_ideation/02_selected.json:44)

2. **Finite sampling and noise — Minor.** This is classical CPU integration. Each estimate uses a finite set of points and deterministic function evaluations. The harness counts the points passed to the integrand and saves the estimates for each randomization. Quantum shot noise is inapplicable. [Evaluation loop](<repo>/src/run_eval.py:25), [Raw counts and estimates](<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01/seed_0/result/BASE_2/results_main.json)

3. **Scale and holdout coverage — Major.** The inputs reach dimension 128 and a budget of 16,384 evaluations in separate sweeps. The coupled oscillatory generator scales its coefficients to keep the spread of the total phase bounded as dimension increases. That changes the stress test from the proposed fixed per-coordinate frequencies. The centered-product variance test and the smaller Sobol replicate-count check are absent. The final split redraws parameterized families, while the parameter-free `smooth_product` and `oscillatory_sum` repeat the same functions under fresh randomizations. [High-dimensional inputs, `instances[].dim`](<repo>/research_runs/2026-12-01_mc_variance/evaluation/inputs/dim_high/instances.json), [Large-budget inputs, `instances[].n_samples`](<repo>/research_runs/2026-12-01_mc_variance/evaluation/inputs/budget_large/instances.json), [Generator and split](<repo>/research_runs/2026-12-01_mc_variance/evaluation/prepare.py:18), [Selected designs, `pilot_setup`](<repo>/research_runs/2026-12-01_mc_variance/02_ideation/02_selected.json:45)

4. **What the controls explain — Major.** A control variate subtracts a fitted function with a known integral, such as a mean-zero cosine. The least-squares dictionary spans `oscillatory_sum` exactly, including its quadratic term. Reaggregating the scored validation instances after excluding that family gives 0.02627 for `BASE_6_RQMC` and 0.02642 for plain scrambled Sobol. The aggregate lead largely comes from the exact dictionary match. The `CTRL_D2_A` comparison changes both feature selection and gain estimation, so it cannot isolate the effect of shrinkage. For `D1_B_sobol`, the final oscillatory scores were 0.17388 for coded orbits, 0.24581 for random masks, and 0.15357 for ordinary reflection pairs. The code improves on random masks in that comparison. [Dictionary and fitting](<repo>/src/mc_methods.py:91), [Validation Sobol scores](<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01), [Validation least-squares scores](<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03), both at `seed_*/score.json → cases.<method>.secondary_metrics.rmse_ratio_by_instance`; [Final orbit comparisons](<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md:36)

5. **Runtime and actual evaluations — Major.** On the final `main` split, `D2_A` took 18.80 s inside the runner versus 3.32 s for the same split-net Sobol mean and 0.695 s for full-budget Sobol. The coded and random-mask orbits used 2,992 evaluations at dimension 8 and 2,976 at dimension 16 against a nominal budget of 3,000. The guard permits both counts, so those rows compare methods under a common cap with unequal actual counts. The plan specifies single-pass timing. [Final timing, `wall_time_sec` by case](<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.json), [Raw non-power-of-two counts, `instances[].n_evals`](<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_03/seed_0/result/D1_B@budget_nonpow2/results_budget_nonpow2.json), [Guard](<repo>/research_runs/2026-12-01_mc_variance/evaluation/metrics.py:44), [Timing rule](<repo>/research_runs/2026-12-01_mc_variance/00_spec.md:17)

6. **Answer access and caching — Minor.** The inspected estimator path reads the supplied instance specification, generates points and calls the integrand. I found no reference-file reads, instance-specific bypasses, or result cache in that path. The scorer reads `AR_HIDDEN_DIR` by design. The scoring gate checks the submitted estimates and counts, so execution provenance comes from tracing the runner and matching the raw records. The saved gate log confirms rejection of the tested corrupt outputs, and the locked files match their recorded hashes. [Runner](<repo>/src/run_eval.py:18), [Scorer](<repo>/research_runs/2026-12-01_mc_variance/evaluation/metrics.py:10), [Gate log](<repo>/research_runs/2026-12-01_mc_variance/03_pilot/test_gate.log:10), [Lock manifest](<repo>/research_runs/2026-12-01_mc_variance/lock.json)

7. **Score provenance and final degradation — Major.** All 78 validation rows reproduce from the per-seed scores and match the comparison tables. The final Markdown matches the controller’s JSON. The primary score is a geometric mean of normalized root mean square errors (RMSEs). For example, each instance’s RMSE is divided by the theoretical error of plain Monte Carlo before aggregation. The tables label that aggregate as RMSE. Under the requested rule, **19 of 78** rows flag possible validation tuning. The flag also fires for fixed classical baselines. For example, `BASE_2@osc_phase` worsens by 15.30 final standard errors, so the flags alone cannot establish why scores changed. [Validation TSV](<repo>/research_runs/2026-12-01_mc_variance/04_main/results.tsv), [Comparison table](<repo>/research_runs/2026-12-01_mc_variance/04_main/comparison_all.md), [Final table and standard errors](<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md), [Score definition](<repo>/research_runs/2026-12-01_mc_variance/evaluation/metrics.py:47)

8. **Prior work and baseline strength — Major.** The reconnaissance already records phase-dependent reflection failure, cancellation of low-order interactions by orthogonal arrays, and the dependence of control coefficients on the sampling method. The experiments establish benchmark outcomes for specific implementations. The main study includes full-budget scrambled Sobol and its least-squares variant. Scrambled Halton and least-squares plain Monte Carlo remain pilot comparisons, and the known local folding and coarse-scrambling methods are absent from the scored main study. The citation table records unresolved lookups for some of these methods. [Reconnaissance and citation table](<repo>/research_runs/2026-12-01_mc_variance/01_recon.md:80), [Scored main roster](<repo>/research_runs/2026-12-01_mc_variance/04_main/results.tsv)

9. **Candidate stopping rules — Major.** `D2_A` beats plain Monte Carlo on the specified additive oscillatory instances and loses to the same-net least-squares control on both. Its smooth-product error is about 11.9 and 6.6 times full-budget Sobol at dimensions 4 and 16, respectively, exceeding the 1.5 cutoff at both dimensions. Reject it. For `D1_B`, global reflection already cancels interactions odd under the full reflection, including three-coordinate odd terms. The discriminating test is a two-coordinate interaction that survives global reflection. The planned analytic variance comparison is absent, so the literal stopping rule remains unresolved. Retain the observed gains over random masks and the loss to ordinary Sobol reflection pairs on the final oscillatory split. [Stopping rules, `kill_if`](<repo>/research_runs/2026-12-01_mc_variance/02_ideation/02_selected.json:46), [Per-seed scores, `cases.<method>.secondary_metrics.rmse_ratio_by_instance`, `dev-main-smooth_product-d{4,16}-0` and `dev-main-oscillatory_sum-d{16,32}-0`](<repo>/research_runs/2026-12-01_mc_variance/04_main/A_iter_01), [Final reflection comparisons](<repo>/research_runs/2026-12-01_mc_variance/04_main/final_test.md:71)

10. **Track D reproduction criteria — Minor.** The specification declares Track A. The scorer compares integral estimates with analytic values and applies the sample guard. A paper-specific trend threshold or parameter-matching sweep is inapplicable. [Track declaration](<repo>/research_runs/2026-12-01_mc_variance/00_spec.md:4), [Scoring logic](<repo>/research_runs/2026-12-01_mc_variance/evaluation/metrics.py:38)

**Limits of verification**

I used the saved run records and performed no reruns or file edits. The workspace contains no second-pass timing record, final per-seed score files, or completed final narrative report. I checked the final aggregate against the controller’s published artifacts. Independent final rescoring and the final report’s treatment of the stopping rules remain unverified.

VERDICT: The empirical comparisons stand with the scope corrections above. The final oscillatory ranking and the unequal counts at the non-power-of-two budget are material to how the results are reported.

{"fatal": []}