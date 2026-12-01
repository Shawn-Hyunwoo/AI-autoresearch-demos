# 사용: python test_gate.py. metrics.py가 (a) 정답을 통과시키고 (b) 불량 결과를 기각하며 (c) SciPy 기준선(BASE_1)을 재현해 통과시키는지 본다.
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp

EVAL = Path(__file__).resolve().parent
INPUTS = EVAL / "inputs" / "main"
HIDDEN = Path(os.environ["AR_HIDDEN_DIR"]) / "main"
manifest = json.loads((HIDDEN / "manifest.json").read_text())


def write_result(d, guard_out, speed_out, times_ms, tests_rc=0, all_ndarray=True, inputs_unchanged=True):
    # run_bench.sh와 같은 형식으로 결과 폴더를 쓴다
    d.mkdir(parents=True, exist_ok=True)
    np.savez(d / "guard_outputs.npz", **guard_out)
    np.savez(d / "speed_outputs.npz", **speed_out)
    (d / "tests_exit_code.txt").write_text(f"{tests_rc}\n")
    (d / "bench.json").write_text(json.dumps({"times_ms": times_ms, "all_ndarray": all_ndarray,
                                              "inputs_unchanged": inputs_unchanged, "peak_traced_mb": 0.0,
                                              "bench_wall_time_sec": 0.0}))


def score(d):
    # metrics.py를 별도 프로세스로 돌려 마지막 줄 JSON을 읽는다
    r = subprocess.run([sys.executable, str(EVAL / "metrics.py"), str(d)], capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


fails = []
with tempfile.TemporaryDirectory(dir=EVAL) as tmp:
    tmp = Path(tmp)
    # (a) 정답: B0 기준 출력 자체를 결과로 쓰면 통과해야 한다
    guard_ok = {f"{c}_{f}": np.load(HIDDEN / "guard" / f"{c}_{f}.npy") for c in manifest["guard"] for f in ("diffuse", "spmv")}
    speed_ok = {c: np.load(HIDDEN / "speed" / f"{c}.npy") for c in manifest["speed"]}
    times_ok = {c: 5.0 for c in manifest["speed"]}
    write_result(tmp / "a", guard_ok, speed_ok, times_ok)
    s = score(tmp / "a")
    print("(a) exact B0 outputs:", s["guard_pass"], s["guard_reason"])
    if not (s["guard_pass"] and s["primary_metric"] == 5.0):
        fails.append("a")

    # (b) 불량 결과: 아래 변형은 모두 guard 실패여야 한다
    first_speed, first_guard = manifest["speed"][0], f"{manifest['guard'][0]}_diffuse"
    bad = {
        "speed_perturb_1e-9": ({**guard_ok}, {**speed_ok, first_speed: speed_ok[first_speed] + 1e-9}, times_ok, {}),
        "guard_nan": ({**guard_ok, first_guard: np.full_like(guard_ok[first_guard], np.nan)}, speed_ok, times_ok, {}),
        "float32_output": ({**guard_ok}, {**speed_ok, first_speed: speed_ok[first_speed].astype(np.float32)}, times_ok, {}),
        "missing_guard_case": ({k: v for k, v in guard_ok.items() if k != first_guard}, speed_ok, times_ok, {}),
        "missing_timing": (guard_ok, speed_ok, {c: 5.0 for c in manifest["speed"][1:]}, {}),
        "tests_failed": (guard_ok, speed_ok, times_ok, {"tests_rc": 1}),
        "inputs_mutated": (guard_ok, speed_ok, times_ok, {"inputs_unchanged": False}),
        "not_ndarray": (guard_ok, speed_ok, times_ok, {"all_ndarray": False}),
    }
    for name, (g, sp_out, t, kw) in bad.items():
        write_result(tmp / name, g, sp_out, t, **kw)
        s = score(tmp / name)
        print(f"(b) {name}: guard_pass={s['guard_pass']} ({s['guard_reason']})")
        if s["guard_pass"]:
            fails.append(f"b:{name}")

    # (c) SoTA 기준선 BASE_1: scipy.sparse.csr_matrix @ x로 같은 확산식을 돌려 결과를 만들고 통과·시간을 확인한다
    def base1_diffuse(indptr, indices, data, x0, alpha, steps):
        A = sp.csr_matrix((data, indices, indptr), shape=(len(indptr) - 1, len(indptr) - 1), copy=True)
        x0 = np.asarray(x0, dtype=np.float64)
        x = x0.copy()
        for _ in range(steps):
            x = (1.0 - alpha) * x0 + alpha * (A @ x)
        return x

    def base1_spmv(indptr, indices, data, x):
        return sp.csr_matrix((data, indices, indptr), shape=(len(indptr) - 1, len(indptr) - 1), copy=True) @ x

    def load(p):
        z = np.load(p)
        return z["indptr"], z["indices"], z["data"], z["x0"], float(z["alpha"]), int(z["steps"])

    guard_c = {}
    for c in manifest["guard"]:
        ip, ix, d, x0, a, st = load(INPUTS / "guard" / f"{c}.npz")
        guard_c[f"{c}_diffuse"], guard_c[f"{c}_spmv"] = base1_diffuse(ip, ix, d, x0, a, st), base1_spmv(ip, ix, d, x0)
    w = load(INPUTS / "warmup.npz")
    base1_diffuse(*w)
    speed_c, times_c = {}, {}
    for c in manifest["speed"]:
        args = load(INPUTS / "speed" / f"{c}.npz")
        t0 = time.perf_counter()
        speed_c[c] = base1_diffuse(*args)
        times_c[c] = (time.perf_counter() - t0) * 1e3
    write_result(tmp / "c", guard_c, speed_c, times_c)
    s = score(tmp / "c")
    print(f"(c) BASE_1 scipy csr_matrix: guard_pass={s['guard_pass']} median_ms={s['primary_metric']} "
          f"max_abs_err={s['secondary_metrics'].get('max_abs_err')}")
    if not s["guard_pass"]:
        fails.append("c")

print("FAIL: " + ", ".join(fails) if fails else "ALL GATE CHECKS PASSED")
sys.exit(1 if fails else 0)
