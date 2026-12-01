#!/bin/bash
# iter 4: equal-footing test of the reflection orbits. D1_B, its random-mask control and global antithetic were all run on
# i.i.d. base points; here the same orbits use scrambled Sobol' base points, so they compete with BASE_2 on the same footing.
# usage: bash run.sh <result_dir>   (seed from AR_SEED; AR_CASES=comma list of case names to restrict)
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
INPUTS="$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs"
METHODS="D1_B_sobol:rm_orbit_sobol CTRL_D1_B_sobol:random_orbit_sobol BASE_3_sobol:antithetic_sobol"
CASES=""
for regime in main osc_phase dim_high dim_low; do
  for pair in $METHODS; do CASES="$CASES ${pair}:$regime"; done
done
mkdir -p "$OUT"
for c in $CASES; do
  IFS=: read -r id method regime <<< "$c"
  case_name="$id"; [ "$regime" != main ] && case_name="$id@$regime"
  if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$case_name,"* ]]; then continue; fi
  python "$REPO/src/run_eval.py" "$method" "$INPUTS/$regime" "$OUT/$case_name"
done
