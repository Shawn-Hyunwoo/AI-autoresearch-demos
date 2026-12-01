# metrics.py: python metrics.py <result_dir> [regime]  -> guard + accuracy JSON on the last stdout line
import json
import math
import os
import sys
from pathlib import Path

res_dir = Path(sys.argv[1])
regime = sys.argv[2] if len(sys.argv) > 2 else "main"
ans = json.loads((Path(os.environ["AR_HIDDEN_DIR"]) / regime / "labels.json").read_text())
out = {"guard_pass": False, "guard_reason": "", "primary_metric": None, "direction": "higher_is_better",
       "wall_time_sec": None, "secondary_metrics": {}}


def fail(reason):
    out["guard_reason"] = reason
    print(json.dumps(out))
    sys.exit(0)


# guard: predictions.json exists and is valid JSON
try:
    pred = json.loads((res_dir / "predictions.json").read_text())
except Exception as e:
    fail(f"predictions.json unreadable: {e}")
ids, labels, scores, kind = pred.get("ids"), pred.get("labels"), pred.get("scores") or [], pred.get("model_kind")
# guard: the result was produced for this regime
if pred.get("regime") != regime:
    fail(f"regime mismatch: {pred.get('regime')} != {regime}")
# guard: evaluated ids are exactly the answer ids (no missing, extra, or duplicate ids)
if not isinstance(ids, list) or len(set(map(str, ids))) != len(ids) or set(map(str, ids)) != set(ans["ids"]):
    fail("evaluation ids do not match the answer ids")
# guard: one label per id, each the integer 0 or 1
if not isinstance(labels, list) or len(labels) != len(ids) or any(type(v) is not int or v not in (0, 1) for v in labels):
    fail("labels must be one integer 0/1 per id")
# guard: scores/probabilities, if given, are one finite number per id
if len(scores) not in (0, len(ids)) or any(type(v) not in (int, float) or not math.isfinite(v) for v in scores):
    fail("scores must be one finite number per id")
# guard: model_kind declared; quantum results need resources.json with qubits, depth, 2q gates, and the regime's shots
if kind not in ("quantum", "classical"):
    fail(f"model_kind must be quantum or classical, got {kind}")
res = {}
if kind == "quantum":
    try:
        res = json.loads((res_dir / "resources.json").read_text())
    except Exception as e:
        fail(f"resources.json unreadable: {e}")
    if any(type(res.get(k)) is not int or res[k] < lo for k, lo in (("n_qubits", 1), ("depth", 1), ("two_qubit_gates", 0))):
        fail("resources.json needs integer n_qubits>=1, depth>=1, two_qubit_gates>=0")
    if res.get("shots") != ans["shots"]:
        fail(f"resources.json shots {res.get('shots')} != regime shots {ans['shots']}")

# metric: test accuracy = correct labels / number of test ids
truth = dict(zip(ans["ids"], ans["labels"]))
n_correct = sum(int(y == truth[str(i)]) for i, y in zip(ids, labels))
wall = pred.get("wall_time_sec")
out.update(guard_pass=True, guard_reason="ok", primary_metric=n_correct / len(ids),
           wall_time_sec=float(wall) if type(wall) in (int, float) and math.isfinite(wall) else None)
out["secondary_metrics"] = {"n_eval": len(ids), "n_correct": n_correct,
                            **{k: res[k] for k in ("n_qubits", "depth", "two_qubit_gates", "shots") if k in res}}
print(json.dumps(out))
