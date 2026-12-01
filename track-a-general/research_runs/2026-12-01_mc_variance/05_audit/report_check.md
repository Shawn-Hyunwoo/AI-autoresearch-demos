I checked all numbers, table entries, file/line references, calculations, and summary claims in the report against the result files (`04_main/final_test.md`, `04_main/final_test.json`, `04_main/comparison_all.md`, `04_main/A_iter_01/seed_0/score.json`, `04_main/A_iter_03/seed_0/score.json`, `04_main/A_iter_03/seed_0/result/D1_B@budget_nonpow2/results_budget_nonpow2.json`, `04_main/notes.md`, `04_main/A_iter_04/agent.md`, `02_ideation/02_selected.json`, `03_pilot/pilot_table.md`, `evaluation/metrics.py`, `evaluation/prepare.py`, `src/run_eval.py`, `src/mc_methods.py`, `env.txt`, and `.git/logs/HEAD`).

### Summary of findings

- **Unmatched numbers check:** All 10 flagged values (`0.4932`, `0.4930`, `0.005707`, `2e-16`, `5e-16`, `0.23959`, `0.078110`, `0.078115`, `0.016307`, `0.016310`) are verified in `04_main/A_iter_01/seed_0/score.json` and `04_main/A_iter_03/seed_0/score.json`.
- **Factual errors found (6 fixes):**
  1. **Section 1 (D1_B summary):** States that D1_B had higher error than simple mirrored pairs on the same base points without exception, contradicting `04_main/final_test.md` where `D1_B@osc_phase` (0.337) beat `BASE_3@osc_phase` (0.381) on random base points.
  2. **Section 2 (RMSE example):** Estimates 0.17 and 0.16 around 1/6 have RMSE `sqrt(((0.17 - 1/6)^2 + (0.16 - 1/6)^2)/2) ≈ 0.00527` (about 0.005), not 0.004.
  3. **Section 3 (guard count):** `04_main/final_test.md` (lines 5-82) and `04_main/final_test.json` contain 78 final cases, not 76.
  4. **Section 3 (BASE_2 vs. BASE_1 ratio):** In `osc_phase`, `BASE_1 / BASE_2 = 0.9759 / 0.2587 ≈ 3.77`, so the range across regimes is 3.8 to 1380 times, not 13 to 1380 times.
  5. **Section 3 (BASE_6_RQMC vs. BASE_2 on other six families):** On `smooth_product` (`0.0004906` vs. `0.0004971`) and `genz_product_peak` (`0.03433` vs. `0.03458`), they differ in the third significant digit (up to 1.3%), while `genz_oscillatory` agrees to five digits; they do not all match to three or four digits.
  6. **Section 4, item 5 (case count):** 19 of 78 final cases (not 76) are worse than validation by more than 3 final standard errors.

```json
{"fixes": [
  {
    "find": "- **Reed-Muller reflection orbits (D1_B).** They had lower error than random reflection orbits of the same size in every regime, but higher error than simple mirrored pairs on the same base points. On integrands that are unchanged under reflection, they multiplied the error by about `sqrt(2d)`.",
    "replace": "- **Reed-Muller reflection orbits (D1_B).** They had lower error than random reflection orbits of the same size in every regime, but higher error than simple mirrored pairs on the same base points in every regime except `osc_phase` with random base points (and in all four regimes with Sobol' base points). On integrands that are unchanged under reflection, they multiplied the error by about `sqrt(2d)`.",
    "why": "04_main/final_test.md:71 and :32 show D1_B@osc_phase (0.3367) had lower error than BASE_3@osc_phase (0.3812) on random base points, whereas D1_B lost to BASE_3 in the other 6 regimes and D1_B_sobol lost to BASE_3_sobol in all 4 regimes (lines 72-75 vs 33-36)."
  },
  {
    "find": "For example, estimates 0.17 and 0.16 around an exact 1/6 give an RMSE of about 0.004.",
    "replace": "For example, estimates 0.17 and 0.16 around an exact 1/6 give an RMSE of about 0.005.",
    "why": "Direct arithmetic: sqrt(((0.17 - 1/6)^2 + (0.16 - 1/6)^2) / 2) = sqrt(2.5) / 300 = 0.005270, which rounds to 0.005, not 0.004."
  },
  {
    "find": "All 76 final cases passed the guard: every estimate was finite and no estimate used more than `n_samples` evaluations (`04_main/final_test.md`, column \"guard\").",
    "replace": "All 78 final cases passed the guard: every estimate was finite and no estimate used more than `n_samples` evaluations (`04_main/final_test.md`, column \"guard\").",
    "why": "04_main/final_test.md has 78 data rows (lines 5-82) and 04_main/final_test.json has 78 entries; all 78 have guard_pass = true."
  },
  {
    "find": "- BASE_2 was between 13 and 1380 times more accurate than plain Monte Carlo. For example, in `dim_low` the scores are 0.000711 against 0.981.",
    "replace": "- BASE_2 was between 3.8 and 1380 times more accurate than plain Monte Carlo. For example, in `dim_low` the scores are 0.000711 against 0.981.",
    "why": "04_main/final_test.md:11 and :18 give BASE_1@osc_phase = 0.975945 and BASE_2@osc_phase = 0.258718, a ratio of 3.77 (about 3.8); 13.7 is the ratio for budget_small, not the minimum across regimes."
  },
  {
    "find": "On the other six families of `main` seed 0, BASE_6_RQMC equals BASE_2 to three or four digits:",
    "replace": "On the other six families of `main` seed 0, BASE_6_RQMC agrees with BASE_2 to two to five significant digits (within 1.3 percent):",
    "why": "04_main/A_iter_03/seed_0/score.json:795-801 vs 04_main/A_iter_01/seed_0/score.json:183-189 show smooth_product 0.0004906 vs 0.0004971 (1.3% difference, matching to 2 digits) and genz_product_peak 0.03433 vs 0.03458 (0.7% difference, matching to 2 digits), while genz_oscillatory matches to 5 digits (0.239592 vs 0.239593)."
  },
  {
    "find": "5. **19 of 76 final cases are worse than validation by more than 3 final standard errors.** Accepted as a fact.",
    "replace": "5. **19 of 78 final cases are worse than validation by more than 3 final standard errors.** Accepted as a fact.",
    "why": "04_main/final_test.md contains 78 final cases (lines 5-82), of which 19 have (final_mean - validation_mean) > 3 * final_se."
  }
]}
```
