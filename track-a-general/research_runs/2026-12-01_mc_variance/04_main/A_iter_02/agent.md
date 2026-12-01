I wrote `04_main/A_iter_02/run.sh` and made one code change. I have not run or scored the main experiment.

**Why this iteration.** Breaking iteration 1's results down by integrand family settled most of what was open:

- **Cross-fitted control-variate method (D2_A):** on families whose shape is not in its basis functions, D2_A, its pointwise-OLS control (fitting the control-variate weights by ordinary least squares on every point), and the plain mean of the same 8 Sobol' sub-samples gave almost the same estimates. Correlation was 0.9998 or higher over 60 trials on one product-peak instance in a quick exploratory check (not scored). So the control-variate step adds almost nothing there. D2_A's only clear gain is on `oscillatory_sum`, whose exact form is in its basis functions. Its gap to the single-net Sobol' baseline (BASE_2) looks like the cost of splitting the budget into 8 nets.
- **Reed-Muller orbit method (D1_B):** it beats its random-mask control on every family. It beats global antithetic only on `genz_oscillatory` (about 0.52 vs 0.59 on main, 0.65 vs 0.78 on osc_phase) and on `smooth_product`.
  - It is much worse on `sobol_g` and `oscillatory_sum`. These are symmetric under reflection, so all points in an orbit return the same value and the error grows by about √(2d).
  - The theory predicts a geometric-mean error ratio of about 5.0 on main and 13.5 on dim_high; measured `sobol_g` gave 4.89 and 12.6. That is within the kill criterion's factor of 2.
  - Scrambled Sobol' beats it in every family.

**What this run adds** (11 new cases, nothing already in the table is rerun):

- **New control, BASE_2_R8:** the plain mean of the same 8 Sobol' nets, with no control variate. It runs on main, osc_phase, dim_high and dim_low. This is the missing falsifying control: it separates any control-variate gain from the cost of splitting the budget. The only code change is this one estimator, `sobol_r8`, added to `src/mc_methods.py`.
- **Low-dimension check (d = 2 and 4):** all candidates, controls and baselines on dim_low. At d = 2 the orbit is the full set of coordinate reflections, so this is where D1_B has its best chance.

**Smoke test:** at `AR_SEED=0` I ran four dim_low cases: BASE_2_R8, D1_B, CTRL_D1_B and D2_A. Each finished without errors in 0.1 to 2.9 s and wrote its result file. The output is in `exploratory/smoke_seed0/`, marked as not scored.

**Not done:** equal-effort tuning (for example D2_A with 4 nets against a 4-net Sobol' mean), the budget sweeps, and a theory check of D1_B's variance on `genz_oscillatory` itself.

DISCOVERY: Iteration 1 broken down by family: D2_A, CTRL_D2_A and the plain 8-net Sobol' mean give almost the same estimates on off-dictionary families (correlation ≥0.9998 in an unscored check), so D2_A's only real gain is on in-dictionary oscillatory_sum. Its kill criterion is effectively met, and this iteration adds the scored 8-net Sobol' control to confirm it.
D1_B beats random-mask orbits everywhere but beats global antithetic only on genz_oscillatory and smooth_product. On the fully reflection-symmetric sobol_g its measured error ratio (4.89 on main, 12.6 on dim_high) is close to the predicted √(2d) amplification (5.0 and 13.5). Scrambled Sobol' beats it in every family.
This iteration adds the scored 8-net Sobol' control on four regimes and a low-dimension (d = 2, 4) run of all methods.
SUMMARY: This round checks whether the cross-fitted control-variate method gains anything beyond splitting the budget into several Sobol' sub-samples.
It adds a plain average over the same sub-samples, with no correction, as a direct control.
It also runs every method on very low dimensions, where the coded-reflection method cancels the most terms and has its best chance to beat simple antithetic pairs and Sobol' points.
NEXT: continue
