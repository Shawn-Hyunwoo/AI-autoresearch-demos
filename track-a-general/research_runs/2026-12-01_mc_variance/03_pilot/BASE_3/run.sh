#!/bin/bash
# BASE_3: estimator mc_methods.antithetic on the main regime (all instances, one seed = ${AR_SEED:-0})
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
python "$REPO/src/run_eval.py" antithetic "$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs/main" "$1"
