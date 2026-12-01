#!/usr/bin/env bash
# A_iter_03: D2_C (pair-informed) vs its exact classical twin with the same pairing prior, plus small-N and 256-shot D2_C.
# Usage: bash run.sh <result_dir>; AR_CASES=<case,case,...> restricts the run; AR_SEED seeds all RNG.
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
M="$REPO/src/models"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 AR_SEED="${AR_SEED:-0}"
mkdir -p "$OUT"

# case folder name, script, optional mode argument (regime is the part after '@', main if none)
CASES="
D2_C@n6_ntr120 d2c_fwht_parity
D2_C@n6_ntr60 d2c_fwht_parity
D2_C@n4_s256 d2c_fwht_parity
D2_C_noisy@n4_s256_p01_noisy d2c_fwht_parity
D2_C_twin d2c_fwht_parity twin
D2_C_twin@n6 d2c_fwht_parity twin
D2_C_twin@n6_ntr120 d2c_fwht_parity twin
D2_C_twin@n6_ntr60 d2c_fwht_parity twin
"

echo "$CASES" | while read -r CASE SCRIPT MODE; do
  [ -z "$CASE" ] && continue
  if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$CASE,"* ]]; then continue; fi
  REGIME="main"; [[ "$CASE" == *@* ]] && REGIME="${CASE#*@}"
  echo "$CASE $REGIME $SCRIPT${MODE:+ $MODE}"  # no trailing blank: xargs -L would join lines
done | xargs -P "${AR_JOBS:-6}" -L 1 bash -c 'mkdir -p "'"$OUT"'/$0" && python "'"$M"'/$2.py" "'"$OUT"'/$0" "$1" $3 > "'"$OUT"'/$0/run.log" 2>&1 || echo "FAILED $0"'
