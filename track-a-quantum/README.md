# toy_quantum_vqc

Small CPU-friendly quantum vs classical benchmark repository for Track A demos.

Starts from a naive 1-layer angle-encoded variational quantum classifier (`src/vqc_baseline.py`, pure NumPy statevector simulator for 4 to 6 qubits) and a basic classical RBF kernel baseline on synthetic periodic parity classification tasks. Designed to test classical surrogate baselines, circuit resource accounting (`resources.json`), finite-shot sampling, and realistic depolarizing noise (`_noisy`) in seconds on CPU.
