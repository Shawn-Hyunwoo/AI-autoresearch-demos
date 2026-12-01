#!/bin/bash
# iter 1: kill-test controls for D1_B (vs random-mask orbits, global antithetic) and D2_A (vs pointwise-OLS QMC-CV),
# both against plain MC and scrambled Sobol', on main, osc_phase (phase/frequency sweep) and dim_high.
# usage: bash run.sh <result_dir>   (seed from AR_SEED; AR_CASES=comma list of case names to restrict)
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
INPUTS="$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs"
METHODS="BASE_1:plain BASE_2:sobol BASE_3:antithetic D1_B:rm_orbit CTRL_D1_B:random_orbit D2_A:d2a_cv CTRL_D2_A:ols_cv_rqmc"
mkdir -p "$OUT"
for regime in main osc_phase dim_high; do
  for pair in $METHODS; do
    id="${pair%%:*}"; method="${pair#*:}"
    case_name="$id"; [ "$regime" != main ] && case_name="$id@$regime"
    if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$case_name,"* ]]; then continue; fi
    python "$REPO/src/run_eval.py" "$method" "$INPUTS/$regime" "$OUT/$case_name"
  done
done
