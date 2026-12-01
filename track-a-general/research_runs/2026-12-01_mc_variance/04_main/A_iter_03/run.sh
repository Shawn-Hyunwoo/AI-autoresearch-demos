#!/bin/bash
# iter 3: (a) budget sweep n = 256, 3000 (not a power of two), 16384 for all candidates, controls and baselines (+ LHS);
# (b) BASE_6_RQMC = pointwise-OLS CV on one full Sobol' net, the equal-effort single-net counterpart of CTRL_D2_A / D2_A.
# usage: bash run.sh <result_dir>   (seed from AR_SEED; AR_CASES=comma list of case names to restrict)
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
INPUTS="$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs"
METHODS="BASE_1:plain BASE_2:sobol BASE_3:antithetic BASE_4:lhs BASE_2_R8:sobol_r8 BASE_6_RQMC:ols_cv_sobol D1_B:rm_orbit CTRL_D1_B:random_orbit D2_A:d2a_cv CTRL_D2_A:ols_cv_rqmc"
CASES=""
for regime in budget_small budget_nonpow2 budget_large; do
  for pair in $METHODS; do CASES="$CASES ${pair}:$regime"; done
done
CASES="$CASES BASE_6_RQMC:ols_cv_sobol:main BASE_6_RQMC:ols_cv_sobol:osc_phase BASE_6_RQMC:ols_cv_sobol:dim_high BASE_6_RQMC:ols_cv_sobol:dim_low"
mkdir -p "$OUT"
for c in $CASES; do
  IFS=: read -r id method regime <<< "$c"
  case_name="$id"; [ "$regime" != main ] && case_name="$id@$regime"
  if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$case_name,"* ]]; then continue; fi
  python "$REPO/src/run_eval.py" "$method" "$INPUTS/$regime" "$OUT/$case_name"
done
