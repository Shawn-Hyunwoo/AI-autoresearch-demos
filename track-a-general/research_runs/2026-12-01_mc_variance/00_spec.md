# Research Plan: Empirical Utility and Failure Regimes of Variance-Reduced Monte Carlo in High-Dimensional Integrals

```yaml
track: "A"
language: "en"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
references: []
push_remote: ""
workspace:
  focus_hint: ["src/estimator.py", "tests/test_estimator.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "All integral estimates are finite float64 values and never exceed the sample evaluation budget n_samples"
  metric: "RMSE against exact analytic integral (lower is better)"
  direction: "lower_is_better"
budget:
  max_iterations: 4
  max_crash_repairs: 2
  max_ideation_rounds: 1
  run_limits: {codex: 4}
  seeds: 3
  seed_parallel: auto
  call_timeout_min: 30
  run_timeout_min: 5
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
      - {provider: agy, model: neon, effort: high, role: lit_search}
  phase2_ideation:
    divergers:
      - {provider: claude, model: opus, effort: medium, lens: "Antithetic variates and stratified variance reduction perspective"}
      - {provider: agy, model: neon, effort: medium, lens: "Quasi-Monte Carlo and control variate comparison perspective"}
    critics:
      - {provider: codex, model: sol, effort: medium}
      - {provider: claude, model: opus, effort: medium}
    selector: {provider: agy, model: neon, effort: high}
  phase3_pilot:
    builder: {provider: claude, model: opus, effort: high}
    explainer: {provider: agy, model: neon, effort: medium}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_a:
    experimenter: {provider: claude, model: opus, effort: medium}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "Verify that candidates and classical baselines (plain_mc_integrate, Sobol QMC, antithetic sampling) are scored fairly under the same n_samples budget and that corrupted outputs are rejected by test_gate.py"
```

## 1. Research Question and Core Hypothesis

Starting from the plain independent-sample Monte Carlo baseline (`plain_mc_integrate`) in `src/estimator.py`, empirically determine the regimes where variance-reduction methods outperform or underperform classical baselines (plain MC, scrambled Sobol QMC) under an identical function-evaluation budget (`n_samples`), spanning both monotone smooth integrands (low to moderate dimensions) and non-monotone oscillatory integrands (high dimensions).

## 2. Expected Direction and Allowed Assumptions

- Every candidate and baseline must use the exact same function evaluation budget (`n_samples`).
- Use only standard numerical libraries already installed in `TTA` (`numpy`, `scipy.stats.qmc`).
- Evaluate and transparently report failure regimes where assumptions break down (for example, positive covariance of antithetic pairs on oscillatory functions), not only favorable regimes.
- Keep sample sizes sized for CPU-only execution finishing in seconds per run without GPUs.

## 3. Project Rules

- Use only `numpy` and `scipy` from the `TTA` environment without installing extra packages.
- Reserve unseen integrand instances or unseen parameter configurations for the final holdout test set.
