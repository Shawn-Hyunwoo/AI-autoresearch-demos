I've written `04_main/A_iter_03/run.sh` and added one new estimator to the code. I have not run the main experiment or scored anything.

**What iterations 1 and 2 already show (from `04_main/comparison_all.md`):**
- **D2_A (the cross-fitted control-variate method):** it is no better than the plain mean of its 8 Sobol' sub-samples, BASE_2_R8. The scores are 0.0468 vs 0.0517 on main, 0.1197 vs 0.1199 on dim_high and 0.3198 vs 0.3197 on osc_phase. Its pointwise-OLS control CTRL_D2_A beats it on main (0.0157), dim_high (0.0375) and dim_low (0.0027). One kill criterion is "fails to beat naive pointwise-OLS QMC-CV", so D2_A meets it. The other half, beating plain MC on oscillatory_sum, was not checked separately.
- **D1_B (the Reed-Muller reflection-orbit method):** scrambled Sobol' beats it in every regime. It also loses to global antithetic on main and dim_high.

**What this run adds (34 new cases; nothing already in the table is rerun):**
- **Budget sweep:** n = 256, 3000 and 16384, for every candidate, control and baseline, plus Latin hypercube sampling (BASE_4). n = 3000 is not a power of two, so a Sobol' set of that size is unbalanced. It also does not divide evenly into the 2d-point orbits or the 8 sub-samples. This tests whether the rankings hold or flip.
- **New baseline, BASE_6_RQMC:** pointwise-OLS control variates on one full-budget Sobol' set. It runs on main, osc_phase, dim_high and dim_low as well as the budget regimes. CTRL_D2_A fits the same way on 8 split sets, so this is the matching single-set baseline. It tells us whether splitting the budget, as D2_A does, has any point.

**Code change:** one function, `ols_cv_sobol`, in `src/mc_methods.py`.

**Smoke test (`AR_SEED=0`, 4 small cases):** all four wrote their result folder without errors, in 0.1 to 8.5 s. The output is in `exploratory/smoke_seed0/`, marked as not scored.

**Runtime risk:** I estimate the full run at roughly 3 to 4 minutes per seed, close to the 5-minute run limit. The slowest cases are expected to be D2_A, CTRL_D2_A and BASE_6_RQMC at n = 16384 and on dim_high.

DISCOVERY: The scored 8-net Sobol' control confirms D2_A is killed: it matches the plain 8-net Sobol' mean on main, osc_phase and dim_high, and loses to pointwise-OLS QMC-CV on main, dim_high and dim_low. D1_B loses to scrambled Sobol' everywhere.
This iteration tests whether these rankings hold across sample budgets (256, 3000 which is not a power of two, and 16384). It also adds pointwise-OLS control variates on one full Sobol' net as the matching single-net baseline for the control-variate methods.
SUMMARY: The cross-fitted control-variate method gains nothing over simply averaging the same Sobol' sub-samples, so this round turns to the questions still open.
First, do the method rankings change when the sample budget is very small, very large, or not a power of two? A budget that is not a power of two breaks the balanced structure that Sobol' points depend on.
Second, a stronger baseline fits the same correction directly on one undivided Sobol' set. It shows whether splitting the budget into sub-samples, as the candidate does, has any point.
NEXT: continue
