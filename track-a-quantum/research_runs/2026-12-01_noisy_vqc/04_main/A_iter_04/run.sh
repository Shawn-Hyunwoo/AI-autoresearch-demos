#!/usr/bin/env bash
# A_iter_04: small-training-set sweep (n4_ntr60, n6_ntr60, n6_ntr120) of prior-free quantum models (D1_A, PQK, fidelity kernel)
# against D2_A, D2_C, their classical twins and the periodic RBF, the only region where D2_A was weak.
# Usage: bash run.sh <result_dir>; AR_CASES=<case,case,...> restricts the run; AR_SEED seeds all RNG.
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
M="$REPO/src/models"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 AR_SEED="${AR_SEED:-0}"
mkdir -p "$OUT"

# case folder name, script, optional mode argument (regime is the part after '@', main if none)
CASES="
D2_A@n4_ntr60 d2a_group_lasso
BASE_3@n4_ntr60 base3_rbf_periodic
BASE_8@n4_ntr60 base8_projected_kernel
D1_A@n4_ntr60 d1a_bell_readout
D2_C@n4_ntr60 d2c_fwht_parity
D2_C_twin@n4_ntr60 d2c_fwht_parity twin
BASE_8@n6_ntr60 base8_projected_kernel
BASE_8@n6_ntr120 base8_projected_kernel
BASE_7@n6 base7_fidelity_kernel
BASE_7@n6_ntr60 base7_fidelity_kernel
D1_A@n6_ntr60 d1a_bell_readout
D1_A_twin@n6_ntr60 d1a_exact_twin
D1_A_twin@n6_ntr120 d1a_exact_twin
"

echo "$CASES" | while read -r CASE SCRIPT MODE; do
  [ -z "$CASE" ] && continue
  if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$CASE,"* ]]; then continue; fi
  REGIME="main"; [[ "$CASE" == *@* ]] && REGIME="${CASE#*@}"
  echo "$CASE $REGIME $SCRIPT${MODE:+ $MODE}"  # no trailing blank: xargs -L would join lines
done | xargs -P "${AR_JOBS:-6}" -L 1 bash -c 'mkdir -p "'"$OUT"'/$0" && python "'"$M"'/$2.py" "'"$OUT"'/$0" "$1" $3 > "'"$OUT"'/$0/run.log" 2>&1 || echo "FAILED $0"'
