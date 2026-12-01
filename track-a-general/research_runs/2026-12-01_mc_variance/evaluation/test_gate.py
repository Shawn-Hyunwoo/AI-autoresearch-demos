"""Gate: (a) a correct small result passes, (b) corrupted results are rejected, (c) plain MC and scrambled Sobol' reproduce."""

import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REF = json.loads((Path(os.environ["AR_HIDDEN_DIR"]) / "main" / "reference.json").read_text())
fails = []


def score(result, name):
    # write result as results_main.json in a fresh dir and run metrics.py on it
    d = Path(tempfile.mkdtemp(dir=TMP, prefix=name))
    (d / "results_main.json").write_text(json.dumps(result) if isinstance(result, dict) else result)
    out = subprocess.run([sys.executable, str(HERE / "metrics.py"), str(d), "main"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


with tempfile.TemporaryDirectory(dir=HERE, prefix="_gate_tmp_") as TMP:
    # (a) correct result: exact + noise at 0.1x plain-MC RMSE, full budget -> guard passes, primary near 0.1
    rng = np.random.default_rng(0)
    good = {"method": "oracle_noise", "wall_time_sec": 0.0, "instances": [
        {"id": iid, "n_samples": g["n_samples"], "n_evals": [g["n_samples"]] * REF["n_reps"],
         "estimates": [float(g["exact"] + 0.1 * g["sd"] / np.sqrt(g["n_samples"]) * z) for z in rng.standard_normal(REF["n_reps"])]}
        for iid, g in REF["instances"].items()]}
    m = score(good, "good")
    check(m["guard_pass"] and 0.05 < m["primary_metric"] < 0.2, f"(a) correct result passes, primary={m['primary_metric']}")

    # (b) corrupted results: each must fail the guard
    bad = {}
    b = copy.deepcopy(good); b["instances"][0]["estimates"][3] = float("nan"); bad["nan estimate"] = b
    b = copy.deepcopy(good); b["instances"][1]["estimates"][0] = float("inf"); bad["inf estimate"] = b
    b = copy.deepcopy(good); b["instances"][2]["estimates"][0] = "0.5"; bad["string estimate"] = b
    b = copy.deepcopy(good); b["instances"][2]["n_evals"][5] += 1; bad["over budget by one"] = b
    b = copy.deepcopy(good); b["instances"][3]["n_evals"] = b["instances"][3]["n_evals"][:-1]; bad["missing n_evals"] = b
    b = copy.deepcopy(good); b["instances"][4]["estimates"].pop(); bad["too few replicates"] = b
    b = copy.deepcopy(good); b["instances"].pop(); bad["missing instance"] = b
    b = copy.deepcopy(good); b["instances"].append(copy.deepcopy(b["instances"][0])); bad["duplicate instance"] = b
    b = copy.deepcopy(good)
    for r in b["instances"]:
        r["id"] = r["id"].replace("dev-", "final-")
    bad["stale ids (other split)"] = b
    bad["truncated json"] = json.dumps(good)[:500]
    for name, b in bad.items():
        m = score(b, "bad")
        check(not m["guard_pass"], f"(b) rejects {name}: {m['guard_reason']}")
    d = Path(tempfile.mkdtemp(dir=TMP))
    out = subprocess.run([sys.executable, str(HERE / "metrics.py"), str(d)], capture_output=True, text=True, check=True)
    check(not json.loads(out.stdout.strip().splitlines()[-1])["guard_pass"], "(b) rejects missing result file")

    # (c) baselines on main: plain MC RMSE ratio ~1 by definition; scrambled Sobol' beats plain MC, strongly on smooth low-d
    res = {}
    for method in ("plain", "sobol"):
        d = Path(tempfile.mkdtemp(dir=TMP, prefix=method))
        subprocess.run([sys.executable, str(REPO / "src" / "run_eval.py"), method, str(HERE / "inputs" / "main"), str(d)],
                       check=True, env={**os.environ, "AR_SEED": "0"})
        out = subprocess.run([sys.executable, str(HERE / "metrics.py"), str(d), "main"], capture_output=True, text=True, check=True)
        res[method] = json.loads(out.stdout.strip().splitlines()[-1])
    p, s = res["plain"], res["sobol"]
    check(p["guard_pass"] and 0.8 < p["primary_metric"] < 1.2, f"(c) plain MC ratio ~1: {p['primary_metric']:.3f}")
    s4 = s["secondary_metrics"]["rmse_ratio_by_instance"]["dev-main-smooth_product-d4-0"]
    check(s["guard_pass"] and s["primary_metric"] < p["primary_metric"] and s4 < 0.05,
          f"(c) Sobol' beats plain MC: geomean {s['primary_metric']:.3f}, smooth_product d4 ratio {s4:.4f}")

print("GATE", "OK" if not fails else f"FAILED: {fails}")
sys.exit(1 if fails else 0)
