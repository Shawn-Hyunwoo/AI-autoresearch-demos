# BASE_4 (also D2_A's L2 control): ridge on all integer harmonics w in {-1,0,1}^d \ {0} (one per +/- pair), CV-tuned.
# Usage: python base4_fourier_ridge.py <result_dir> [regime]
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import kernel_ridge_cv, load_regime, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
REGS = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3, 1e4)
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
t0 = time.perf_counter()

# frequency set Omega_1 / {+-}: first non-zero entry positive (40 for d=4, 364 for d=6)
d = x_tr.shape[1]
omega = np.array([w for w in itertools.product((-1, 0, 1), repeat=d) if any(w) and w[np.flatnonzero(w)[0]] > 0])
f_tr = np.concatenate([np.cos(x_tr @ omega.T), np.sin(x_tr @ omega.T)], 1)
f_te = np.concatenate([np.cos(x_te @ omega.T), np.sin(x_te @ omega.T)], 1)
# linear ridge with intercept = kernel ridge with K = F F^T + 1
scores, info = kernel_ridge_cv([f_tr @ f_tr.T + 1.0], [f_te @ f_tr.T + 1.0], y_tr, regs=REGS)
info["n_frequencies"] = len(omega)
save_result(RESULT_DIR, REGIME, ids, scores, "classical", time.perf_counter() - t0, extra=info)
