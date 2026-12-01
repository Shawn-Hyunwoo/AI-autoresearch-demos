# BASE_1: analytic Bayes rule of the repo generator (ceiling reference, no learning). Usage: python base1_bayes.py <result_dir> [regime]
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import load_regime, save_result

RESULT_DIR = sys.argv[1]
REGIME = sys.argv[2] if len(sys.argv) > 2 else "main"
x_tr, y_tr, x_te, ids, cfg = load_regime(REGIME)
t0 = time.perf_counter()

# decision rule: sign of the generator's signal (src/vqc_baseline.py make_parity_dataset)
signal = np.cos(x_te[:, 0] - x_te[:, 1]) * np.cos(x_te[:, 2] - x_te[:, 3])
if x_te.shape[1] >= 6:
    signal = signal + 0.5 * np.cos(x_te[:, 4] - x_te[:, 5])
save_result(RESULT_DIR, REGIME, ids, signal, "classical", time.perf_counter() - t0)
