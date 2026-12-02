# Research Plan: Reproducing Synthetic Matrix Trace Estimation Claims from Hutch++ (arXiv:2010.09649)

```yaml
track: "D"
language: "ko"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
paper: "papers/hutchpp_2010.09649.pdf"
author_code: ""
push_remote: ""
workspace:
  focus_hint: ["src/trace_baseline.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "Relative errors for all claims are finite float64 values evaluated under the same matrix-vector query budget (m)"
  metric: "Per-claim trend match (trend_ok) and order-of-magnitude scale match (scale_ok)"
  direction: "higher_is_better"
budget:
  max_iterations: 3
  max_crash_repairs: 2
  run_limits: {codex: 3}
  seeds: 3
  seed_parallel: auto
  call_timeout_min: 30
  run_timeout_min: 5
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
  phase1_paper:
    reader: {provider: claude, model: opus, effort: high}
    cross_reader: {provider: agy, model: neon, effort: high}
  phase3_pilot:
    builder: {provider: claude, model: opus, effort: high}
    explainer: {provider: agy, model: neon, effort: medium}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_d:
    reproducer: {provider: claude, model: opus, effort: medium}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "Confirm Hutchinson baseline and Hutch++ run cleanly on reduced synthetic matrix sizes and produce valid trend_ok and scale_ok verdicts"
```

## 1. Research Question and Core Hypothesis

Reproduce the CPU-feasible synthetic power-law spectrum matrix experiments from Section 6.1 (Figure 1: `Lambda_ii = i^{-c}`, `c in {2, 1.5, 1, 0.5}`, comparing error scaling and ordering of Hutchinson, Hutch++, and NA-Hutch++) in Meyer et al. (2021), "Hutch++: Optimal Stochastic Trace Estimation" (`arXiv:2010.09649`), judging trend and order-of-magnitude agreement per claim.

## 2. Expected Direction and Allowed Assumptions

- During the claim-selection checkpoint, prioritize the Section 6.1 synthetic matrix claims over the large external graph experiments in Section 6.2 for fast CPU execution.
- If constructing dense `d = 5000` random orthogonal matrices `Q` repeatedly exceeds CPU runtime budgets (target seconds to tens of seconds per iteration), either exploit orthogonal invariance transparently or document reduced dimensions via `reduced.txt`.

## 3. Project Rules

- Use only `numpy` and `scipy` from the `TTA` environment.
- Keep the local paper PDF (`papers/hutchpp_2010.09649.pdf`) excluded from git commits and pushes.
