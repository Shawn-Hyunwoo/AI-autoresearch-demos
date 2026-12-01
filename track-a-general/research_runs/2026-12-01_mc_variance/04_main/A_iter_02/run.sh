#!/bin/bash
# iter 2: (a) BASE_2_R8 = 8-net Sobol' mean without CV, the missing control separating CV gain from net-splitting cost
# for D2_A / CTRL_D2_A on main, osc_phase, dim_high, dim_low; (b) dim_low sweep (d = 2, 4) for both candidates and baselines.
# usage: bash run.sh <result_dir>   (seed from AR_SEED; AR_CASES=comma list of case names to restrict)
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
INPUTS="$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs"
CASES="BASE_2_R8:sobol_r8:main BASE_2_R8:sobol_r8:osc_phase BASE_2_R8:sobol_r8:dim_high BASE_2_R8:sobol_r8:dim_low
BASE_1:plain:dim_low BASE_2:sobol:dim_low BASE_3:antithetic:dim_low D1_B:rm_orbit:dim_low CTRL_D1_B:random_orbit:dim_low
D2_A:d2a_cv:dim_low CTRL_D2_A:ols_cv_rqmc:dim_low"
mkdir -p "$OUT"
for c in $CASES; do
  IFS=: read -r id method regime <<< "$c"
  case_name="$id"; [ "$regime" != main ] && case_name="$id@$regime"
  if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$case_name,"* ]]; then continue; fi
  python "$REPO/src/run_eval.py" "$method" "$INPUTS/$regime" "$OUT/$case_name"
done
