#!/usr/bin/env bash
# 사용: bash run_bench.sh <result_dir>. 저장소 src/spmv.py의 spmv/diffuse를 정확도 세트와 속도 세트에서 돌려 result_dir에 쓴다.
set -euo pipefail
RESULT_DIR="$1"
EVAL_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$EVAL_DIR/../../.." && pwd)"
mkdir -p "$RESULT_DIR"

# guard 일부: 저장소 테스트(tests/test_spmv.py)를 pytest 없이 실행하고 종료 코드와 출력을 기록
set +e
( cd "$REPO" && python tests/test_spmv.py ) > "$RESULT_DIR/tests.log" 2>&1
echo $? > "$RESULT_DIR/tests_exit_code.txt"
set -e

python - "$RESULT_DIR" "$EVAL_DIR/inputs/main" "$REPO/src" <<'EOF'
import gc, json, os, platform, sys, time, tracemalloc
import numpy as np, scipy
result_dir, inputs, src = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, src)
from spmv import diffuse, spmv
manifest = json.load(open(os.path.join(inputs, "manifest.json")))
t_start = time.perf_counter()

def load(path):
    z = np.load(path)
    return z["indptr"], z["indices"], z["data"], z["x0"], float(z["alpha"]), int(z["steps"])

# 정확도 세트: 케이스마다 diffuse와 spmv(x0)를 한 번씩 부르고, 반환형·입력 불변 여부를 기록
guard_out, all_ndarray, inputs_unchanged = {}, True, True
for name in manifest["guard"]:
    indptr, indices, data, x0, alpha, steps = load(os.path.join(inputs, "guard", name + ".npz"))
    before = [a.copy() for a in (indptr, indices, data, x0)]
    y = diffuse(indptr, indices, data, x0, alpha=alpha, steps=steps)
    s = spmv(indptr, indices, data, x0)
    all_ndarray &= isinstance(y, np.ndarray) and isinstance(s, np.ndarray)
    inputs_unchanged &= all(np.array_equal(b, a) for b, a in zip(before, (indptr, indices, data, x0)))
    guard_out[name + "_diffuse"], guard_out[name + "_spmv"] = np.asarray(y), np.asarray(s)
np.savez(os.path.join(result_dir, "guard_outputs.npz"), **guard_out)

# 워밍업: 측정 입력과 다른 시드의 같은 크기 입력으로 한 번 부른다(import, 지연 초기화 비용 제거)
w = load(os.path.join(inputs, "warmup.npz"))
diffuse(w[0], w[1], w[2], w[3], alpha=w[4], steps=w[5])

# metric: 속도 세트의 서로 다른 입력마다 diffuse를 정확히 한 번 부르고 그 한 번의 시간(ms)을 기록
speed_out, times_ms = {}, {}
for name in manifest["speed"]:
    indptr, indices, data, x0, alpha, steps = load(os.path.join(inputs, "speed", name + ".npz"))
    gc.collect()
    t0 = time.perf_counter()
    y = diffuse(indptr, indices, data, x0, alpha=alpha, steps=steps)
    t1 = time.perf_counter()
    times_ms[name] = (t1 - t0) * 1e3
    all_ndarray &= isinstance(y, np.ndarray)
    speed_out[name] = np.asarray(y)
np.savez(os.path.join(result_dir, "speed_outputs.npz"), **speed_out)

# 보조 지표: 워밍업 입력으로 한 번 더 불러 diffuse 한 번의 Python 힙 최대 할당량(MB)을 잰다(시간 측정과 분리)
tracemalloc.start()
diffuse(w[0], w[1], w[2], w[3], alpha=w[4], steps=w[5])
peak_mb = tracemalloc.get_traced_memory()[1] / 2**20
tracemalloc.stop()

# 기록: 시간, guard 플래그, 환경 정보를 bench.json 하나에 저장
json.dump({
    "times_ms": times_ms,
    "all_ndarray": bool(all_ndarray),
    "inputs_unchanged": bool(inputs_unchanged),
    "peak_traced_mb": peak_mb,
    "bench_wall_time_sec": time.perf_counter() - t_start,
    "env": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "cpu_count": os.cpu_count()},
}, open(os.path.join(result_dir, "bench.json"), "w"), indent=1)
print("bench done:", len(times_ms), "speed inputs, median ms =", float(np.median(list(times_ms.values()))))
EOF
