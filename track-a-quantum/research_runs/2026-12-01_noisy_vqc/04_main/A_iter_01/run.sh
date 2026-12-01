#!/usr/bin/env bash
# A_iter_01: kill_if (falsification) panel for D1_A, D2_A, D2_C against tuned classical baselines and their controls,
# on locked inputs. Usage: bash run.sh <result_dir>; AR_CASES=<case,case,...> restricts the run; AR_SEED seeds all RNG.
set -euo pipefail
OUT="$1"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
M="$REPO/src/models"
# single-threaded BLAS per process; cases run in parallel instead
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 AR_SEED="${AR_SEED:-0}"
mkdir -p "$OUT"

# case folder name -> script (regime is the part after '@', main if none)
CASES="
BASE_1 base1_bayes
BASE_2 base2_rbf_raw
BASE_3 base3_rbf_periodic
BASE_4 base4_fourier_ridge
BASE_5 base5_naive_vqc
BASE_7 base7_fidelity_kernel
BASE_8 base8_projected_kernel
D1_A d1a_bell_readout
D1_A_local d1a_local_ablation
D1_A_twin d1a_exact_twin
D2_A d2a_group_lasso
D2_C d2c_fwht_parity
D2_C_xy d2c_unentangled_xy
D1_A@n4_s256 d1a_bell_readout
D1_A_local@n4_s256 d1a_local_ablation
D2_C@n4_exact d2c_fwht_parity
D2_C_xy@n4_exact d2c_unentangled_xy
BASE_3@n6 base3_rbf_periodic
BASE_4@n6 base4_fourier_ridge
BASE_8@n6 base8_projected_kernel
D1_A@n6 d1a_bell_readout
D1_A_local@n6 d1a_local_ablation
D1_A_twin@n6 d1a_exact_twin
D2_A@n6 d2a_group_lasso
D2_C@n6 d2c_fwht_parity
D2_C_xy@n6 d2c_unentangled_xy
BASE_3@n6_ntr60 base3_rbf_periodic
BASE_4@n6_ntr60 base4_fourier_ridge
D2_A@n6_ntr60 d2a_group_lasso
BASE_3@n6_ntr120 base3_rbf_periodic
BASE_4@n6_ntr120 base4_fourier_ridge
D2_A@n6_ntr120 d2a_group_lasso
D1_A_noisy@n4_p01_noisy d1a_bell_readout
D1_A_local_noisy@n4_p01_noisy d1a_local_ablation
D2_C_noisy@n4_p01_noisy d2c_fwht_parity
D2_C_xy_noisy@n4_p01_noisy d2c_unentangled_xy
D1_A_noisy@n4_s256_p01_noisy d1a_bell_readout
D1_A_local_noisy@n4_s256_p01_noisy d1a_local_ablation
D1_A_noisy@n6_p01_noisy d1a_bell_readout
D2_C_noisy@n6_p01_noisy d2c_fwht_parity
D2_C_xy_noisy@n6_p01_noisy d2c_unentangled_xy
"

echo "$CASES" | while read -r CASE SCRIPT; do
  [ -z "$CASE" ] && continue
  if [ -n "${AR_CASES:-}" ] && [[ ",$AR_CASES," != *",$CASE,"* ]]; then continue; fi
  REGIME="main"; [[ "$CASE" == *@* ]] && REGIME="${CASE#*@}"
  echo "$CASE $REGIME $SCRIPT"
done | xargs -P "${AR_JOBS:-6}" -L 1 bash -c 'mkdir -p "'"$OUT"'/$0" && python "'"$M"'/$2.py" "'"$OUT"'/$0" "$1" > "'"$OUT"'/$0/run.log" 2>&1 || echo "FAILED $0"'
