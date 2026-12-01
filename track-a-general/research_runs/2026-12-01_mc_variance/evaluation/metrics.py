"""usage: python metrics.py <result_dir> [regime]  -> last stdout line is one JSON object."""

import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

RES_DIR = Path(sys.argv[1])
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
REF = json.loads((Path(os.environ["AR_HIDDEN_DIR"]) / REGIME / "reference.json").read_text())
OUT = {"guard_pass": False, "guard_reason": "", "primary_metric": None, "direction": "lower_is_better",
       "wall_time_sec": None, "secondary_metrics": {}}


def finish(reason):
    OUT["guard_reason"] = reason
    print(json.dumps(OUT))
    sys.exit(0)


# guard: result file exists and parses
path = RES_DIR / f"results_{REGIME}.json"
if not path.exists():
    finish(f"missing {path.name}")
try:
    res = json.loads(path.read_text())
    rows = {r["id"]: r for r in res["instances"]}
except (ValueError, KeyError, TypeError):
    finish("result file is not valid JSON with instances[].id")
OUT["wall_time_sec"] = res.get("wall_time_sec")

# guard: result instance ids are exactly the reference ids (no missing, extra, duplicate or stale ids)
if set(rows) != set(REF["instances"]) or len(rows) != len(res["instances"]):
    finish("instance ids differ from reference")

ratio, rmse = {}, {}
for iid, gt in REF["instances"].items():
    est, nev = rows[iid].get("estimates"), rows[iid].get("n_evals")
    # guard: exactly n_reps estimates per instance, each a finite float64
    if not isinstance(est, list) or len(est) != REF["n_reps"] or not all(type(e) is float and math.isfinite(e) for e in est):
        finish(f"{iid}: estimates missing, wrong count, non-float or non-finite")
    # guard: every estimate used between 1 and n_samples function evaluations (harness-counted)
    if not isinstance(nev, list) or len(nev) != REF["n_reps"] or not all(type(k) is int and 0 < k <= gt["n_samples"] for k in nev):
        finish(f"{iid}: n_evals missing or exceeds budget n_samples={gt['n_samples']}")
    # metric: RMSE over replicates against the exact analytic integral
    rmse[iid] = math.sqrt(sum((e - gt["exact"]) ** 2 for e in est) / len(est))
    # metric: RMSE in units of the plain-MC RMSE sd(f)/sqrt(n) at the same budget (1.0 = plain MC), floored at 1e-6
    ratio[iid] = max(rmse[iid] / (gt["sd"] / math.sqrt(gt["n_samples"])), 1e-6)

# primary: geometric mean over instances of the RMSE ratio (scale-free across integrands; lower is better)
geo = lambda xs: math.exp(sum(math.log(x) for x in xs) / len(xs))
fam = defaultdict(list)
for iid, x in ratio.items():
    fam[iid.split("-")[2]].append(x)
OUT.update(guard_pass=True, guard_reason="ok", primary_metric=geo(list(ratio.values())))
# secondary: per-family geomean ratio, worst instance ratio, raw RMSE per instance
OUT["secondary_metrics"] = {"n_instances": len(ratio), "max_rmse_ratio": max(ratio.values()),
                            "rmse_ratio_by_family": {k: geo(v) for k, v in fam.items()},
                            "rmse_ratio_by_instance": ratio, "rmse_by_instance": rmse}
print(json.dumps(OUT))
