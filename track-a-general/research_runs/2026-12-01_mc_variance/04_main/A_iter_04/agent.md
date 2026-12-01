I wrote `04_main/A_iter_04/run.sh`, which adds 12 new cases. Nothing already in the cumulative table is rerun. I have not run the main experiment.

**Why this comparison.** The Reed-Muller orbit method (D1_B) loses to scrambled Sobol' in every regime. But D1_B, its random-mask control and global antithetic all used independent random starting points, while Sobol' uses a low-discrepancy point set (points spread more evenly than random ones). So the earlier comparison mixed two things: the orbit structure and the kind of points. This iteration gives all three orbit methods scrambled Sobol' starting points and puts them up against plain scrambled Sobol' (BASE_2) at the same budget.

**New cases.** `D1_B_sobol`, `CTRL_D1_B_sobol` (the random-mask control) and `BASE_3_sobol` (global antithetic), each on main, osc_phase, dim_high and dim_low. osc_phase is the regime that matters most: it is the only one where D1_B beat global antithetic.

**Code change.** In `src/mc_methods.py`, `orbit_mean`, `rm_orbit` and `random_orbit` now take an optional source for the starting points. I added three thin wrappers: `rm_orbit_sobol`, `random_orbit_sobol` and `antithetic_sobol`. When no source is given, the code draws exactly the same random numbers as before, so existing D1_B and CTRL_D1_B results are unaffected.

**Smoke test.** With seed 0, all three dim_low cases wrote their result folders without errors, in about 0.2 s each. The output is in `exploratory/smoke_seed0/` and is not scored.

**What I left out.** I did not add the R=4 version of D2_A from the plan. In the earlier runs D2_A scored almost the same as the plain average of its 8 Sobol' sub-samples. With 4 sub-samples its correction step can only shrink further, so it would not overturn the kill. That is my reasoning, not a measured result.

DISCOVERY: D1_B, its random-mask control and global antithetic were all scored on independent random starting points, so the loss to scrambled Sobol' mixes the orbit structure with the kind of points. This iteration runs all three orbits on scrambled Sobol' starting points against plain Sobol' at the same budget, with osc_phase as the key regime.
SUMMARY: The reflection-orbit method has so far been compared with Sobol' points while using purely random points itself, which is not a fair match.
This round gives it, its random-mask control and simple mirrored pairs the same evenly spread Sobol' points, and checks whether mirroring adds anything on top of Sobol' alone.
The question matters most for oscillating integrands, the only case where the orbit method had beaten simple mirrored pairs.
NEXT: done
