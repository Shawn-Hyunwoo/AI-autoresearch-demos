#!/usr/bin/env bash
# D2_C_xy: kill_if control for D2_C, unentangled X/Y readout. Pilot = main regime, one seed (AR_SEED, default 0). Usage: bash run.sh <result_dir>
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
# single-threaded BLAS: on a shared box multithreaded BLAS made small solves ~100x slower
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 AR_SEED="${AR_SEED:-0}"
python "$REPO/src/models/d2c_unentangled_xy.py" "$1" main
