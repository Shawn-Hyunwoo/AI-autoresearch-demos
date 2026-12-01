I built the harness and all ten pilot scripts, and each one ran without errors. The gate passes (exit 0): it accepts a correct result, rejects 11 kinds of broken result, and reproduces plain MC and scrambled Sobol'.

**How results are scored (main metric, lower is better).** For each integrand instance, the RMSE is taken over 32 independent repeats against the exact closed-form integral. It is then divided by the RMSE plain MC would get with the same budget (sd(f)/√n). The main number is the geometric mean of that ratio over all instances, so plain MC ≈ 1.0. Dividing makes integrands of very different size comparable. Each ratio is floored at 1e-6, so a method that is exact on one instance cannot dominate the average. Raw RMSE per instance and a per-family breakdown are also reported.

**Guard.** A result fails if any of these hold:
- an estimate is not a finite float, or an instance has the wrong number of repeats;
- the number of integrand evaluations is not between 1 and `n_samples`;
- the instance ids differ in any way from the answer ids (missing, extra, duplicate, or from the other split).

The evaluation count comes from a counting wrapper in `run_eval.py`, so methods do not report their own counts.

**Test problems.** There are 7 integrand families: the repo's `smooth_product` and `oscillatory_sum`, plus Genz oscillatory, product-peak, Gaussian and continuous, and the Sobol' G function. All dimensions are powers of two.

| Regime | Dimensions | Budget n |
|---|---|---|
| main | 4, 16, 32 | 4096 |
| dim_low | 2, 4 | 4096 |
| dim_high | 64, 128 | 4096 |
| budget_small | 8, 16 | 256 |
| budget_large | 8, 16 | 16384 |
| budget_nonpow2 | 8, 16 | 3000 |
| osc_phase | 8, 32 (Genz oscillatory only, 8 random phase/frequency instances each) | 4096 |

budget_nonpow2 is kept separate because Sobol' loses its balance off powers of two. The final holdout draws fresh parameters with new ids. `smooth_product` and `oscillatory_sum` have no parameters, so their final instances are the same functions under new ids; this is noted in a prepare.py comment.

**Pilot scores (main regime, seed 0, from `metrics.py` run on `03_pilot/_selfcheck2/<id>`):**

| id | Method | Score | Run time |
|---|---|---|---|
| BASE_1 | plain MC | 1.003 | 0.4 s |
| BASE_2 | scrambled Sobol' | 0.014 | 0.7 s |
| BASE_3 | antithetic | 0.645 | 0.6 s |
| BASE_4 | LHS | 0.126 | 1.1 s |
| BASE_5 | scrambled Halton | 0.095 | 2.8 s |
| BASE_6 | pointwise OLS control variates on MC points | 0.058 | 9.6 s |
| D1_B | Reed-Muller reflection orbits | 1.107 | 0.6 s |
| CTRL_D1_B | random-mask orbits (D1_B's control) | 1.333 | 0.4 s |
| D2_A | cross-fitted OMP control variates | 0.047 | 68 s* |
| CTRL_D2_A | pointwise OLS control variates on 8 Sobol' sets (D2_A's control) | 0.016 | 13.3 s |

*D2_A's 68 s was before the thread fix below; it then took 18.7 s on main at seed 1.

Sanity checks that behave as theory predicts:
- Antithetic sampling gets 1.415 on the Sobol' G function, which is symmetric about 1/2; theory gives √2 for that case.
- D1_B gets about 5 on Sobol' G and on `oscillatory_sum`, the expected failure when the integrand is symmetric.

**Things to know before approving:**
- **Easy main regime.** The main integrands are close to additive (sums of one-coordinate effects), so Sobol' scores 0.014. On `oscillatory_sum`, Sobol', LHS and CTRL_D2_A hit the 1e-6 floor. For the last of these, the control-variate dictionary contains the integrand's exact terms. The Genz families and Sobol' G are not in that dictionary, so they act as the out-of-dictionary check the critics asked for.
- **Thread setting added.** `run_eval.py` now sets `OMP_NUM_THREADS=1` by default. Multithreaded linear algebra was 3.6x slower here (D2_A on main: 68 s vs 18.9 s). With it, the slowest regime is D2_A on dim_high at 57 s, under the 5-minute limit.
- **Split of the control-variate baseline.** The plan lists the OLS control-variate baseline (BASE_6) as "MC and RQMC". I made BASE_6 the plain-MC version and used the Sobol' version as CTRL_D2_A, D2_A's control.
- **Leftover folders.** A hook blocked `rm -rf`, so `03_pilot/_selfcheck/` (a partial first run) and `03_pilot/_selfcheck2/` (self-check results) are still there, together about 0.7 MB. Delete them before committing if you don't want them in the repo.
- **Dimension limit.** D1_B asserts that d is a power of two.

**Files created:**
- `evaluation/prepare.py`: draws the instances for all 7 regimes, checks the exact formulas against numerical integration, writes inputs to `evaluation/inputs/<regime>/instances.json`, and writes exact values, sd and budgets to `$AR_HIDDEN_DIR/<regime>/reference.json`. It also writes the final split to `$AR_HIDDEN_DIR/final/inputs/<regime>/` and `$AR_HIDDEN_DIR/final/<regime>/`.
- `evaluation/metrics.py` (45 lines of code): checks the guard on `results_<regime>.json` and prints the JSON line.
- `evaluation/test_gate.py`: (a) passes a correct result; (b) rejects NaN, inf, string estimates, one evaluation over budget, missing evaluation counts, too few repeats, missing, duplicate or other-split ids, truncated JSON, and a missing file; (c) confirms plain MC scores about 1 and Sobol' beats it.
- `src/integrands.py`: builds the integrand from an instance's family and parameters, reusing the repo's two integrands.
- `src/mc_methods.py`: all estimators: plain (wraps `plain_mc_integrate`), sobol, antithetic, lhs, halton, ols_cv_mc, rm_orbit, random_orbit, ols_cv_rqmc, d2a_cv.
- `src/run_eval.py`: runs one method on one regime with seed `AR_SEED`, counts evaluations, and writes `results_<regime>.json`.
- `03_pilot/{BASE_1..BASE_6,D1_B,CTRL_D1_B,D2_A,CTRL_D2_A}/run.sh`: each runs `bash run.sh <result_dir>` on the full main regime with one seed. Main is small, so the full set doubles as the smallest case, and the id check in the guard still works.
