#!/bin/bash
# 파일럿: 가장 작은 경우(d=1000, 20회 반복, AR_SEED 시드 하나)로 C1~C8 폴더에 result.json을 쓴다. reduced.txt에 축소 사실을 남긴다.
set -euo pipefail
OUT="$1"; mkdir -p "$OUT"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
export AR_SEED="${AR_SEED:-0}"
# 작은 QR·pinv에서 20스레드 OpenBLAS가 1~8스레드보다 약 15배 느려서 8로 고정한다 (수치 방법은 바뀌지 않는다)
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-8}"
python "$REPO/src/hutchpp_synthetic.py" "$HERE/../evaluation/inputs/main/config.json" "$OUT" 1000 20
