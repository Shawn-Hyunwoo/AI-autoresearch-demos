# BASE_2: RBF kernel ridge on raw coordinates, gamma and reg tuned by 5-fold CV on train. Usage: python base2_rbf_raw.py <result_dir> [regime]
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import kernel_ridge_cv, load_regime, rbf_options, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
t0 = time.perf_counter()

k_tr, k_te = rbf_options(x_tr, x_te)
scores, info = kernel_ridge_cv(k_tr, k_te, y_tr)
save_result(RESULT_DIR, REGIME, ids, scores, "classical", time.perf_counter() - t0, extra=info)
