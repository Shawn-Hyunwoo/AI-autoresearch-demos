#!/bin/bash
# D2_A: estimator mc_methods.d2a_cv on the main regime (all instances, one seed = ${AR_SEED:-0})
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
python "$REPO/src/run_eval.py" d2a_cv "$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs/main" "$1"
