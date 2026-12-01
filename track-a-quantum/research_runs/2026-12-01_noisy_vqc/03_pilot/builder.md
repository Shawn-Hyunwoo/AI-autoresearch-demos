The evaluation harness and all 14 pilots run without errors, and `test_gate.py` exits 0. A previous builder run had already written almost everything. I checked it against the spec rather than rewriting it, and the only file I added is a new scratch folder of pilot results.

**What I checked**
- **prepare.py:** re-running it reproduces all 12 input regimes byte-for-byte (md5 before and after). It wrote fresh answers to the self-check `AR_HIDDEN_DIR`, including `final/`.
- **metrics.py:** 47 code lines, under the 50-line limit.
- **test_gate.py:** exits 0. (a) A correct result scores 1.0, and the same result with one flipped label scores 0.99. (b) All 13 deliberately broken results are rejected. (c) The Bayes rule (BASE_1) scores 1.0, it agrees with the 5%-flipped train labels at 0.945, and the naive VQC (BASE_5) passes the guard.
- **Pilots:** every pilot passed the guard on the `main` regime (4 qubits, 1024 shots, no noise, seed 0). Results are in `03_pilot/_pilot_check_r2/`.

| id | role | accuracy | time |
|---|---|---|---|
| BASE_1 | Bayes rule (exact formula, ceiling) | 1.00 | 0.1 s |
| BASE_2 | RBF kernel on raw coordinates | 0.58 | 0.1 s |
| BASE_3 | RBF kernel on (cos x, sin x) | 0.61 | 0.1 s |
| BASE_4 | Fourier ridge on all ±1 frequencies | 0.69 | 0.1 s |
| BASE_5 | naive 1-layer VQC | 0.60 | 1.4 s |
| BASE_6 | 2-layer data re-uploading VQC | 0.52 | 61.6 s |
| BASE_7 | fidelity quantum kernel | 0.61 | 0.3 s |
| BASE_8 | projected quantum kernel | 0.74 | 0.4 s |
| D1_A | Bell-pair readout | 0.82 | 0.1 s |
| D1_A_local | D1_A's kill_if control (local readout, same shots) | 0.77 | 0.3 s |
| D1_A_twin | D1_A features computed exactly | 0.82 | 0.1 s |
| D2_A | group-lasso Fourier surrogate | 0.86 | 0.5 s |
| D2_C | Walsh-Hadamard parity classifier | 0.88 | 0.2 s |
| D2_C_xy | D2_C's kill_if control (no entanglement, X/Y readout) | 0.69 | 0.3 s |

The accuracies are from metrics.py runs on `03_pilot/_pilot_check_r2/<id>` with `AR_SEED=0`, key `primary_metric`.

**Problems for the main experiment**
1. **BASE_6 will exceed the 5-minute run limit at 6 qubits.** One forward pass takes 1.23 s at n=6 versus 0.12 s at n=4. The optimizer uses numerical gradients with 31 parameters for up to 60 iterations, so a run would take about 40 minutes. The 3rd argument of `base6_reupload_vqc.py` sets the iteration count; about 5 iterations would fit the limit.
2. **BASE_6 is undertrained.** Its pilot accuracy is 0.52, near chance, with a final train loss of 0.52. Any quantum-versus-classical comparison that uses it is weak until it is trained better.
3. **D2_C uses knowledge of the task.** Its fixed qubit pairs (0,1), (2,3), (4,5) are exactly the pairs the data generator couples, so its 0.88 depends partly on that. The code says so in a comment.
4. **Test labels have no label noise.** Train labels keep the generator's 5% random flips, but test labels are clean, which is why the Bayes rule scores 1.0 instead of about 0.95. This is a design choice of the earlier run and is noted in `prepare.py`.

The older scratch folders `03_pilot/_smoke/` and `03_pilot/_pilot_check/` are from the previous run and I left them in place. I made no git operations.

**Files (paths under `research_runs/2026-12-01_noisy_vqc/` and `src/`)**
- `evaluation/prepare.py`: builds the 12 regimes (main, n4_exact, n4_s256, n4_p005_noisy, n4_p01_noisy, n4_s256_p01_noisy, n4_ntr60, n4_ntr120, n6, n6_p01_noisy, n6_ntr60, n6_ntr120) from the repo's data generator with fixed seeds. Answers go to `$AR_HIDDEN_DIR/<regime>/`. The final test set uses the same training data and 100 new, non-overlapping test points, written to `$AR_HIDDEN_DIR/final/`.
- `evaluation/metrics.py`: the guard checks the regime name, exact id match, one 0/1 label per id, finite scores, and for quantum models a `resources.json` with qubits, depth, two-qubit gates and the regime's shot count. The metric is accuracy, printed as one JSON line.
- `evaluation/test_gate.py`: (a) correct results pass, (b) 13 broken results are rejected, (c) BASE_1 is reproduced and BASE_5 passes the guard. Exits 0 or 1.
- `03_pilot/<id>/run.sh` (14 of them, ids as in the table): runs one model on the main regime with `AR_SEED`.
- `src/common.py`: shared pieces — input loading, result writing, cross-validated ridge, and a density-matrix simulator with depolarizing noise after every gate plus shot sampling.
- `src/models/*.py` (14 files): one script per baseline, candidate and control.
- `03_pilot/_pilot_check_r2/`: this run's pilot results and error logs.
