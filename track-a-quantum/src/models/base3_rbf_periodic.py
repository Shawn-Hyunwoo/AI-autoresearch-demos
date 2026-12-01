# BASE_3: RBF kernel ridge on periodic coordinates (cos x, sin x), CV-tuned. Usage: python base3_rbf_periodic.py <result_dir> [regime]
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import kernel_ridge_cv, load_regime, rbf_options, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
t0 = time.perf_counter()

f_tr = np.concatenate([np.cos(x_tr), np.sin(x_tr)], 1)
f_te = np.concatenate([np.cos(x_te), np.sin(x_te)], 1)
k_tr, k_te = rbf_options(f_tr, f_te)
scores, info = kernel_ridge_cv(k_tr, k_te, y_tr)
save_result(RESULT_DIR, REGIME, ids, scores, "classical", time.perf_counter() - t0, extra=info)
