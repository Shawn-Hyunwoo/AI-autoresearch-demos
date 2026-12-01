#!/usr/bin/env bash
# D1_A_local: kill_if control for D1_A, local Z/X readout at matched shots. Pilot = main regime, one seed (AR_SEED, default 0). Usage: bash run.sh <result_dir>
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
# single-threaded BLAS: on a shared box multithreaded BLAS made small solves ~100x slower
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 AR_SEED="${AR_SEED:-0}"
python "$REPO/src/models/d1a_local_ablation.py" "$1" main
