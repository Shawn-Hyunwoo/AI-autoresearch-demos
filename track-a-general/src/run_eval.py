"""Run one estimator on every instance of a regime; write results_<regime>.json for metrics.py.

usage: python src/run_eval.py <method> <inputs/<regime> dir> <result_dir>   (seed from env AR_SEED)
"""

import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")  # small matrices: multithreaded BLAS was 3.6x slower here
import numpy as np

import mc_methods
from integrands import make_integrand

METHOD, INPUT_DIR, OUT_DIR = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
SEED = int(os.environ.get("AR_SEED", "0"))
estimator = getattr(mc_methods, METHOD)

spec = json.loads((INPUT_DIR / "instances.json").read_text())
t0 = time.perf_counter()
rows = []
for i, inst in enumerate(spec["instances"]):
    fn, d, n = make_integrand(inst), inst["dim"], inst["n_samples"]
    estimates, n_evals = [], []
    for r in range(spec["n_reps"]):
        # the harness, not the method, counts every point passed to f
        count = [0]

        def f(u):
            assert u.ndim == 2 and u.shape[1] == d
            count[0] += u.shape[0]
            return np.asarray(fn(u), dtype=np.float64)

        est = estimator(f, d, n, np.random.default_rng([SEED, i, r]))
        estimates.append(float(est))
        n_evals.append(int(count[0]))
    rows.append({"id": inst["id"], "n_samples": n, "estimates": estimates, "n_evals": n_evals})
wall = time.perf_counter() - t0

OUT_DIR.mkdir(parents=True, exist_ok=True)
out = {"method": METHOD, "regime": spec["regime"], "seed": SEED, "wall_time_sec": wall, "instances": rows}
(OUT_DIR / f"results_{spec['regime']}.json").write_text(json.dumps(out))
print(f"{METHOD} {spec['regime']} seed={SEED}: {len(rows)} instances in {wall:.1f}s")
