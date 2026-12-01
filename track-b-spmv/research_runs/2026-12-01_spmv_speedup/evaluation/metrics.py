# 사용: python metrics.py <result_dir> [regime]. run_bench.sh 결과를 숨김 기준과 비교해 guard와 metric을 JSON 한 줄로 낸다.
import json
import os
import sys
from pathlib import Path

import numpy as np

result_dir = Path(sys.argv[1])
regime = sys.argv[2] if len(sys.argv) > 2 else "main"
hidden = Path(os.environ["AR_HIDDEN_DIR"]) / regime
out = {"guard_pass": False, "guard_reason": "", "primary_metric": None, "direction": "lower_is_better",
       "wall_time_sec": None, "secondary_metrics": {}}


def check():
    # 결과 파일: bench.json, 두 출력 npz, 테스트 종료 코드가 모두 있어야 한다
    manifest = json.loads((hidden / "manifest.json").read_text())
    bench = json.loads((result_dir / "bench.json").read_text())
    guard_out = np.load(result_dir / "guard_outputs.npz")
    speed_out = np.load(result_dir / "speed_outputs.npz")
    tests_rc = int((result_dir / "tests_exit_code.txt").read_text().strip())
    out["wall_time_sec"] = bench["bench_wall_time_sec"]
    # 비교 쌍: 정확도 세트(diffuse, spmv)와 속도 세트(diffuse)의 모든 출력 대 B0 기준 출력
    pairs = [(guard_out, f"{c}_{f}", hidden / "guard" / f"{c}_{f}.npy") for c in manifest["guard"] for f in ("diffuse", "spmv")]
    pairs += [(speed_out, c, hidden / "speed" / f"{c}.npy") for c in manifest["speed"]]
    max_err = 0.0
    for store, key, ref_path in pairs:
        # guard: 출력이 있고, float64이고, 모양이 같고, NaN/Inf가 없다
        if key not in store.files:
            return f"missing output {key}"
        got, ref = store[key], np.load(ref_path)
        if got.dtype != np.float64 or got.shape != ref.shape:
            return f"{key}: dtype {got.dtype} shape {got.shape}, expected float64 {ref.shape}"
        if not np.all(np.isfinite(got)):
            return f"{key}: NaN/Inf in output"
        max_err = max(max_err, float(np.max(np.abs(got - ref), initial=0.0)))
    out["secondary_metrics"]["max_abs_err"] = max_err
    # guard: B0 대비 최대 절대 오차 <= 1e-12
    if max_err > manifest["tol_max_abs_err"]:
        return f"max_abs_err {max_err:.3e} > {manifest['tol_max_abs_err']}"
    # guard: tests/test_spmv.py 통과, 반환형이 np.ndarray, 호출자 입력 배열 불변
    if tests_rc != 0:
        return f"tests/test_spmv.py exit code {tests_rc}"
    if not bench["all_ndarray"] or not bench["inputs_unchanged"]:
        return f"all_ndarray={bench['all_ndarray']} inputs_unchanged={bench['inputs_unchanged']}"
    # metric: 속도 세트 입력별 한 번 측정한 diffuse 시간(ms)의 중앙값. 모든 입력이 측정되어 있어야 한다
    times = [bench["times_ms"][c] for c in manifest["speed"] if c in bench["times_ms"]]
    if len(times) != len(manifest["speed"]) or not np.all(np.isfinite(times)):
        return f"timed {len(times)} of {len(manifest['speed'])} speed inputs"
    out["primary_metric"] = float(np.median(times))
    out["secondary_metrics"].update(min_ms=float(np.min(times)), max_ms=float(np.max(times)),
                                    n_speed_inputs=len(times), peak_traced_mb=bench.get("peak_traced_mb"))
    return None


try:
    reason = check()
except Exception as e:  # 파일 누락·형식 오류는 guard 실패
    reason = f"{type(e).__name__}: {e}"
out["guard_pass"] = reason is None
out["guard_reason"] = reason or "all outputs within 1e-12 of B0, finite, float64; tests pass; inputs unchanged"
print(json.dumps(out))
