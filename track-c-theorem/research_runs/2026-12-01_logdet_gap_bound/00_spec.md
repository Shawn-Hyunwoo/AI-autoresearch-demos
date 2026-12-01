# Research Plan: Trace-Dependent Non-Asymptotic Upper Bound on the SPD Log-Determinant Jensen Gap

```yaml
track: "C"
language: "ko"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
references: []
push_remote: ""
workspace:
  focus_hint: ["src/spectrum_utils.py", "tests/test_spectrum_utils.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "0 numerical counterexamples, all 4 probe categories (extreme, singular, equality, typical) covered, and bound tightness verified as dimension doubles"
  metric: "Proof logic soundness, 0 counterexamples, bounded B(n)/actual ratio across increasing n"
  direction: "lower_is_better"
budget:
  max_crash_repairs: 2
  max_ideation_rounds: 1
  max_debate_rounds: 2
  run_limits: {codex: 4}
  call_timeout_min: 30
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
      - {provider: agy, model: neon, effort: high, role: lit_search}
  phase2_ideation:
    divergers:
      - {provider: claude, model: opus, effort: high, lens: "Convex analysis and extreme-point spectral perspective"}
      - {provider: agy, model: neon, effort: high, lens: "Eigenvalue variance and second-moment sharpened bound perspective"}
    critics:
      - {provider: codex, model: sol, effort: high}
      - {provider: claude, model: opus, effort: high}
    selector: {provider: agy, model: neon, effort: high}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_c:
    prover: {provider: claude, model: opus, effort: high}
    refuter:
      provider: codex
      model: sol
      effort: high
      after_quota: {provider: agy, model: neon, effort: high}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "Track C replaces the scoring pilot with the Phase 4 four-category numerical counterexample hunter and bound tightness check"
```

## 1. Research Question and Core Hypothesis

For an `n x n` symmetric positive definite (SPD) matrix `A` whose eigenvalues lie in `[m, M]` (`0 < m < M`) with known normalized trace `mu = tr(A)/n` and (optionally) eigenvalue variance `v = (1/n) sum (lambda_i - mu)^2`, prove a non-asymptotic upper bound on the log-determinant Jensen gap `G(A) = log(mu) - (1/n) log det(A)`. Target a bound that is strictly tighter than trace-free `[m, M]` bounds, characterizes equality conditions, and stays tight as dimension `n` grows.

## 2. Expected Direction and Allowed Assumptions

- If literature survey shows that the first-moment trace bound is already known, advance to a strictly stronger variant incorporating eigenvalue variance `v` or spectral symmetry constraints.
- The refuter's numerical counterexample hunter must cover all four required probe categories (`extreme`, `singular` such as `m -> 0+`, `m -> M`, `mu -> m`, `equality`, and `typical`) and verify the bound-to-actual maximum ratio while doubling dimension (`n = 8, 16, 32, 64`).

## 3. Project Rules

- Run numerical verification on CPU in seconds using only `numpy` and `scipy` from the `TTA` environment.
