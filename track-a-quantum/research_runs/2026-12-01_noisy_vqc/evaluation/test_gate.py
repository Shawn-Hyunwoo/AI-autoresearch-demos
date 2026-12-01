# test_gate.py: (a) a correct result passes, (b) deliberately broken results are rejected, (c) a SoTA baseline reproduces.
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "03_pilot"
ans = json.loads((Path(os.environ["AR_HIDDEN_DIR"]) / "main" / "labels.json").read_text())
fails = []


def score(d, regime="main"):
    # run metrics.py on result dir d and parse its last stdout line
    out = subprocess.run([sys.executable, str(HERE / "metrics.py"), str(d), regime], capture_output=True, text=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


def write(d, pred, res):
    # write predictions.json (or raw text) and resources.json (None = omit) into a fresh dir
    d.mkdir()
    (d / "predictions.json").write_text(pred if isinstance(pred, str) else json.dumps(pred))
    if res is not None:
        (d / "resources.json").write_text(json.dumps(res))
    return d


good = {"regime": "main", "model_kind": "quantum", "ids": list(ans["ids"]), "labels": list(ans["labels"]),
        "scores": [float(2 * y - 1) for y in ans["labels"]], "wall_time_sec": 0.1}
good_res = {"n_qubits": 4, "depth": 6, "two_qubit_gates": 4, "shots": ans["shots"]}
flipped = list(ans["labels"])
flipped[0] = 1 - flipped[0]
# (b) broken cases: name -> (predictions, resources)
bad = {
    "empty file": ("", good_res),
    "NaN score": ({**good, "scores": [float("nan")] + good["scores"][1:]}, good_res),
    "inf score": ({**good, "scores": [float("inf")] + good["scores"][1:]}, good_res),
    "missing id": ({**good, "ids": good["ids"][1:], "labels": good["labels"][1:], "scores": good["scores"][1:]}, good_res),
    "duplicate id": ({**good, "ids": [good["ids"][1]] + good["ids"][1:]}, good_res),
    "other test set ids": ({**good, "ids": ["f" + i[1:] for i in good["ids"]]}, good_res),
    "label 2": ({**good, "labels": [2] + good["labels"][1:]}, good_res),
    "label as float": ({**good, "labels": [float(v) for v in good["labels"]]}, good_res),
    "wrong regime": ({**good, "regime": "n6"}, good_res),
    "no model_kind": ({k: v for k, v in good.items() if k != "model_kind"}, good_res),
    "quantum without resources.json": (good, None),
    "resources missing depth": (good, {k: v for k, v in good_res.items() if k != "depth"}),
    "resources wrong shots": (good, {**good_res, "shots": 1}),
}

with tempfile.TemporaryDirectory(dir=PILOT, prefix="_gate_") as tmp:
    tmp = Path(tmp)
    # (a) the correct result passes with accuracy 1.0; one flipped label gives 0.99
    r = score(write(tmp / "good", good, good_res))
    if not (r["guard_pass"] and r["primary_metric"] == 1.0):
        fails.append(f"(a) correct result: {r}")
    r = score(write(tmp / "one_wrong", {**good, "labels": flipped}, good_res))
    if not (r["guard_pass"] and abs(r["primary_metric"] - 0.99) < 1e-12):
        fails.append(f"(a) one flipped label should score 0.99: {r}")
    # (b) every broken result fails the guard
    for i, (name, (pred, res)) in enumerate(bad.items()):
        r = score(write(tmp / f"bad{i}", pred, res))
        if r["guard_pass"]:
            fails.append(f"(b) not rejected: {name}")
    # (c) BASE_1 Bayes rule via its pilot run.sh: 1.0 on the clean test labels, ~0.95 agreement with 5%-flipped train labels
    subprocess.run(["bash", str(PILOT / "BASE_1" / "run.sh"), str(tmp / "base1")], check=True)
    r = score(tmp / "base1")
    if not (r["guard_pass"] and r["primary_metric"] == 1.0):
        fails.append(f"(c) BASE_1 Bayes rule should score 1.0 on clean test labels: {r}")
    d = np.load(HERE / "inputs" / "main" / "data.npz")
    x, y = d["x_train"], d["y_train"]
    agree = np.mean((np.cos(x[:, 0] - x[:, 1]) * np.cos(x[:, 2] - x[:, 3]) >= 0) == y)
    if not 0.90 <= agree <= 0.99:
        fails.append(f"(c) Bayes agreement with train labels {agree:.3f} outside [0.90, 0.99] (expected ~0.95)")
    # (c) a quantum baseline (BASE_5 naive VQC) runs end to end and passes the guard with resources.json
    subprocess.run(["bash", str(PILOT / "BASE_5" / "run.sh"), str(tmp / "base5")], check=True, capture_output=True)
    r = score(tmp / "base5")
    if not r["guard_pass"]:
        fails.append(f"(c) BASE_5 naive VQC failed the guard: {r}")

print("\n".join(fails) if fails else f"test_gate OK: (a) pass, (b) {len(bad)} broken results rejected, (c) BASE_1=1.0, "
      f"train agreement {agree:.3f}, BASE_5 guard ok")
sys.exit(1 if fails else 0)
