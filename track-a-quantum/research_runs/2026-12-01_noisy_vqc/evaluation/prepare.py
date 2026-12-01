# prepare.py: fixed train/test inputs per regime, hidden test labels, and the final-test set.
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "src"))
from vqc_baseline import make_parity_dataset  # repo's generator: periodic phase-correlation parity on [0, 2pi)^n

HIDDEN = Path(os.environ["AR_HIDDEN_DIR"])
N_TRAIN_POOL = 200  # spec: N_train <= 200
N_TEST = 100        # spec: N_val <= 100
TRAIN_FLIP = 0.05   # train labels keep the repo's 5% label-flip noise
# test labels are clean (noise_flip=0): accuracy measures recovery of the true rule, so the Bayes rule scores 1.0
DATA_SEEDS = {4: (1004, 2004, 3004), 6: (1006, 2006, 3006)}  # n_qubits: (train seed, test seed, final-test seed)
NOISE_MODEL = ("depolarizing rho->(1-p)rho+p*I/2^k(x)Tr_k(rho) after every 1q (k=1) and 2q (k=2) gate, "
               "including basis-change gates; shots = total shots per input (split across settings if several)")

# regimes: name -> (n_qubits, n_train, shots per input or None=exact, depol_p); all regimes of one n share the same data
REGIMES = {
    "main":              (4, 200, 1024, 0.0),
    "n4_exact":          (4, 200, None, 0.0),
    "n4_s256":           (4, 200, 256, 0.0),
    "n4_p005_noisy":     (4, 200, 1024, 0.005),
    "n4_p01_noisy":      (4, 200, 1024, 0.01),
    "n4_s256_p01_noisy": (4, 200, 256, 0.01),
    "n4_ntr60":          (4, 60, 1024, 0.0),
    "n4_ntr120":         (4, 120, 1024, 0.0),
    "n6":                (6, 200, 1024, 0.0),
    "n6_p01_noisy":      (6, 200, 1024, 0.01),
    "n6_ntr60":          (6, 60, 1024, 0.0),
    "n6_ntr120":         (6, 120, 1024, 0.0),
}

# data: per qubit count, one train pool and two independent test draws (main, final) with fixed seeds
pools = {}
for n, (s_tr, s_te, s_fi) in DATA_SEEDS.items():
    x_tr, y_tr = make_parity_dataset(N_TRAIN_POOL, n_features=n, noise_flip=TRAIN_FLIP, seed=s_tr)
    x_te, y_te = make_parity_dataset(N_TEST, n_features=n, noise_flip=0.0, seed=s_te)
    x_fi, y_fi = make_parity_dataset(N_TEST, n_features=n, noise_flip=0.0, seed=s_fi)
    # check: final-test points share no row with train or main test
    assert not (set(map(tuple, x_fi)) & (set(map(tuple, x_te)) | set(map(tuple, x_tr))))
    pools[n] = (x_tr, y_tr, {"main": (x_te, y_te, "t"), "final": (x_fi, y_fi, "f")})


def write(inp_dir, hid_dir, regime, x_tr, y_tr, x_te, y_te, ids, cfg):
    # public input: train x/y, test x and ids, regime config (no test labels)
    inp_dir.mkdir(parents=True, exist_ok=True)
    np.savez(inp_dir / "data.npz", x_train=x_tr, y_train=y_tr, x_test=x_te, test_ids=np.array(ids))
    (inp_dir / "config.json").write_text(json.dumps(cfg, indent=1))
    # hidden answer: test ids, clean test labels, and the shots value resources.json must report
    hid_dir.mkdir(parents=True, exist_ok=True)
    ans = {"regime": regime, "ids": ids, "labels": [int(v) for v in y_te],
           "shots": "exact" if cfg["shots"] is None else cfg["shots"], "n_qubits": cfg["n_qubits"]}
    (hid_dir / "labels.json").write_text(json.dumps(ans))


# write: main inputs to evaluation/inputs/<regime>/, final inputs to $AR_HIDDEN_DIR/final/inputs/<regime>/ (same train, new test)
for regime, (n, n_train, shots, p) in REGIMES.items():
    x_tr, y_tr, tests = pools[n]
    cfg = {"regime": regime, "n_qubits": n, "n_train": n_train, "n_test": N_TEST, "shots": shots,
           "depol_p": p, "noise_model": NOISE_MODEL, "train_label_flip": TRAIN_FLIP}
    for split, inp_dir, hid_dir in [("main", HERE / "inputs" / regime, HIDDEN / regime),
                                    ("final", HIDDEN / "final" / "inputs" / regime, HIDDEN / "final" / regime)]:
        x_te, y_te, prefix = tests[split]
        ids = [f"{prefix}{n}_{i:03d}" for i in range(N_TEST)]
        write(inp_dir, hid_dir, regime, x_tr[:n_train], y_tr[:n_train], x_te, y_te, ids, cfg)
print(f"wrote {len(REGIMES)} regimes: {', '.join(REGIMES)}")
