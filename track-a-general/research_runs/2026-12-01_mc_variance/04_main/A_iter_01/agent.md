I added `04_main/A_iter_01/run.sh` to run the kill-test comparisons for both shortlisted methods. I did not change any source code; it reuses the estimators the pilot already built in `src/mc_methods.py`.

- **Cases:** seven methods on three input sets (main, osc_phase and dim_high), 21 cases in total. The methods are plain MC, scrambled Sobol', global antithetic, the Reed-Muller orbit method and its random-mask control, and the cross-fitted OMP control-variate method and its pointwise-OLS control. Main cases get a folder named `<id>`; the others get `<id>@<regime>`. `AR_CASES` limits the run to the listed cases, and the seed comes from `AR_SEED`.
- **Smoke test:** I ran only two small cases at `AR_SEED=0`: BASE_1 on main and D1_B on osc_phase. Each took 0.4 s, finished without errors and wrote its `results_<regime>.json`. I did not score them and did not run anything else.
- **Leftover folder:** the smoke output is still in `A_iter_01/smoke_seed0/`. Leave it out of scoring.
- **Not included:** tuning both methods and their baselines to the same degree, the budget and non-power-of-two input sets, and a check of the Reed-Muller variance against its theoretical prediction. Those are for later iterations.

DISCOVERY: To test both shortlisted methods against their kill criteria, this iteration runs each next to its falsifying control and the classical baselines at the same budget on main, osc_phase and dim_high. The Reed-Muller orbits are compared with same-size random-mask orbits and global antithetic; the cross-fitted OMP control variate is compared with pointwise-OLS control variates on the same Sobol' points.
SUMMARY: This round checks whether either new method's core idea actually does the work.
For the coded-reflection method, the question is whether its structured reflections beat random reflections of the same count and simple antithetic pairs, especially on oscillating integrands with varying phase and in high dimension.
For the cross-fitted control-variate method, the question is whether its extra replicate-level step beats a plain regression fit on the same points, and how both compare with plain Monte Carlo and scrambled Sobol' at the same evaluation budget.
NEXT: continue
