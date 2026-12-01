#!/bin/bash
# CTRL_D1_B: estimator mc_methods.random_orbit on the main regime (all instances, one seed = ${AR_SEED:-0})
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
python "$REPO/src/run_eval.py" random_orbit "$REPO/research_runs/2026-12-01_mc_variance/evaluation/inputs/main" "$1"
