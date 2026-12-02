#!/bin/bash
# 시도 2: 1회차에서 경향이 틀린 C3, C4, C5, C7만 다시 돌린다. d=5000, 반복은 논문대로 200회(고유기저 계산으로 시간 단축). 시드는 AR_SEED.
set -euo pipefail
OUT="$1"; mkdir -p "$OUT"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
export AR_SEED="${AR_SEED:-0}"
# 시드 3개가 동시에 돌 수 있어 프로세스당 6스레드로 고정한다 (20코어)
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-6}"
TRIALS="${AR_TRIALS:-200}"  # smoke 용으로만 줄인다
python "$REPO/src/hutchpp_synthetic_eig.py" "$HERE/../../evaluation/inputs/main/config.json" "$OUT" 5000 "$TRIALS" C3,C4,C5,C7
