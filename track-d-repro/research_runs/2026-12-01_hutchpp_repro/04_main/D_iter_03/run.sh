#!/bin/bash
# 시도 3: 경향이 틀린 C5만 2회차와 같은 설정(d=5000, 200회, 고유기저 정확 계산)으로 다시 돌린다. 바꿀 빠진 설정이 남지 않아 설정 변경 없음. 시드는 AR_SEED.
set -euo pipefail
OUT="$1"; mkdir -p "$OUT"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
export AR_SEED="${AR_SEED:-0}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-6}"
TRIALS="${AR_TRIALS:-200}"  # smoke 용으로만 줄인다
python "$REPO/src/hutchpp_synthetic_eig.py" "$HERE/../../evaluation/inputs/main/config.json" "$OUT" 5000 "$TRIALS" C5
