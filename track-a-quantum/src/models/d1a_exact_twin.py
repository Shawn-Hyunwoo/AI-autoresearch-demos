# D1_A exact classical twin: the Bell-readout features in closed form (prod of cos(xi-xj), cos(xi+xj)), same ridge.
# Upper bound for D1_A at infinite shots and zero noise. Usage: python d1a_exact_twin.py <result_dir> [regime]
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import kernel_ridge_cv, load_regime, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
REGS = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
n = x_tr.shape[1]
t0 = time.perf_counter()


def matchings(qs):
    # all perfect matchings of the qubit list (3 for n=4, 15 for n=6)
    if not qs:
        return [[]]
    return [[(qs[0], qs[k])] + m for k in range(1, len(qs)) for m in matchings(qs[1:k] + qs[k + 1:])]


M = matchings(list(range(n)))
choices = [c for r in range(1, n // 2 + 1) for sub in itertools.combinations(range(n // 2), r)
           for c in itertools.product(*[[(k, 1), (k, -1)] for k in sub])]


def features(x):
    # same column order as d1a_bell_readout.py: s=+1 -> cos(xi-xj), s=-1 -> cos(xi+xj)
    return np.stack([np.prod([np.cos(x[:, m[k][0]] - s * x[:, m[k][1]]) for k, s in c], 0) for m in M for c in choices], 1)


f_tr, f_te = features(x_tr), features(x_te)
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)
save_result(RESULT_DIR, REGIME, ids, scores, "classical", time.perf_counter() - t0,
            extra={**info, "n_features": f_tr.shape[1]})
