#!/bin/bash
# 시도 1: 논문 크기 d=5000, 반복은 5분 제한 때문에 30회(논문 200회). 시드는 AR_SEED. C1~C8 폴더에 result.json을 쓴다.
set -euo pipefail
OUT="$1"; mkdir -p "$OUT"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
export AR_SEED="${AR_SEED:-0}"
# 시드 3개가 동시에 돌 수 있어 프로세스당 6스레드로 고정한다 (20코어)
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-6}"
TRIALS="${AR_TRIALS:-30}"  # smoke 용으로만 줄인다
python "$REPO/src/hutchpp_synthetic.py" "$HERE/../../evaluation/inputs/main/config.json" "$OUT" 5000 "$TRIALS"
# C1은 결정적 계산이라 반복 횟수와 무관하다. 나머지 주장에만 축소 사실을 남긴다
for c in C2 C3 C4 C5 C6 C7 C8; do
  echo "reduced: trials=$TRIALS (paper 200), d=5000 unchanged; run_timeout 5 min" > "$OUT/$c/reduced.txt"
done
