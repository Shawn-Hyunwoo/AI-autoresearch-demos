```json
{
  "sota_baselines": [
    {
      "id": "BASE_1",
      "name": "Analytic Bayes-Optimal Classifier (0.95 Population Upper Bound)",
      "kind": "classical",
      "source": "src/vqc_baseline.py:8-25"
    },
    {
      "id": "BASE_2",
      "name": "Tuned Raw-Coordinate RBF Kernel (Ridge / SVM)",
      "kind": "classical",
      "source": "src/vqc_baseline.py:90-105; Bowles et al. (2024) arXiv:2403.07059; Kakavand et al. (2026) arXiv:2604.18837; Siraj B et al. (2026) arXiv:2611.05442"
    },
    {
      "id": "BASE_3",
      "name": "Tuned Periodic RBF Kernel on (cos x, sin x) Coordinates",
      "kind": "classical",
      "source": "Tompkins & Ramos (2019/2020) arXiv:1805.04982"
    },
    {
      "id": "BASE_4",
      "name": "Classical Random Fourier Features / Integer-Frequency Fourier Ridge Surrogate",
      "kind": "classical",
      "source": "Schreiber et al. (2023) arXiv:2206.11740; Landman et al. (2022) arXiv:2210.13200; Sweke et al. (2025) arXiv:2309.11647; Sahebi et al. (2025) arXiv:2505.15902"
    },
    {
      "id": "BASE_5",
      "name": "Naive 1-Layer VQC Baseline",
      "kind": "quantum",
      "source": "src/vqc_baseline.py:48-87"
    },
    {
      "id": "BASE_6",
      "name": "Multi-Layer Data Re-Uploading VQC",
      "kind": "quantum",
      "source": "Perez-Salinas et al. (2020) arXiv:1907.02085; Schuld et al. (2021) arXiv:2008.08605"
    },
    {
      "id": "BASE_7",
      "name": "Bandwidth-Tuned Fidelity Quantum Kernel (FQK / QSVM)",
      "kind": "quantum",
      "source": "Havlicek et al. (2019) arXiv:1804.11326; Shaydulin & Wild (2022) arXiv:2111.05451; Bhalgami (2026) arXiv:2610.42029"
    },
    {
      "id": "BASE_8",
      "name": "Projected Quantum Kernel (PQK)",
      "kind": "quantum",
      "source": "Huang et al. (2021) arXiv:2011.01938; Schnabel & Roth (2025) arXiv:2409.04406"
    }
  ],
  "selected_candidates": [
    {
      "id": "D1_A",
      "title": "Bell-Pair Interferometric Readout (Entangled Measurement as a Shot-Efficient Feature Estimator)",
      "mechanism": "Encode RY(x_q) on each qubit with no trainable circuit gates. Partition qubits into disjoint pairs across all perfect matchings M (3 for n=4, 15 for n=6). For each matching, measure every pair (i, j) in the Bell basis via CNOT(i -> j), H on i, and Z-basis measurement. Compute unbiased single-shot estimators u = 2*[Phi+] - 2*[Psi-] for cos(x_i - x_j) and v = 2*[Phi-] - 2*[Psi+] for cos(x_i + x_j), then take subset products over pairs in each matching (8 features per matching, 24 total for n=4; 26 per matching for n=6). Train regularized ridge or logistic regression on shot-averaged features, splitting S total shots evenly across matchings. Simulate via batched NumPy density matrices with gate-local depolarizing noise (p in {0, 0.005, 0.01}) applied after every gate including the CNOT and H readout gates, plus finite-shot Born sampling.",
      "quantum_rationale": "Because two-qubit ZZ and XX observables commute, a single entangled Bell-basis measurement jointly estimates both cos(x_i - x_j) and cos(x_i + x_j) in one bounded single-shot outcome from {-2, 0, 2}, whereas local single-qubit measurements must split the shot budget across separate Z and X bases and incur roughly double the variance.",
      "pilot_setup": "Run on n=4 (extending to n=6 in main experiments), N_train=200, N_val=100, 3 seeds, shots in {256, 1024, exact}, and gate-local depolarizing noise p in {0, 0.01} (including measurement gates). Evaluate paired accuracy on identical held-out examples and identical total shots against the local-measurement ablation (same 24 features estimated from separate Z-basis and X-basis shots), the exact closed-form classical twin, tuned raw RBF, tuned periodic RBF on (cos x, sin x), Fourier surrogate, naive VQC, and a 2-layer data re-uploading VQC. Record resources.json with depth 3, n/2 two-qubit gates per matching times number of matchings, and per-matching plus total shots. Expected runtime under 10 seconds on CPU.",
      "kill_if": "Discard if at shots=256 (matched total shots and identical held-out splits), Bell readout validation accuracy fails to beat the matched-shot local-measurement ablation by at least 2 percentage points over 3 seeds. Always report the exact classical twin as the upper bound and the shot count needed to come within 1 percentage point of the twin relative to the 2-layer re-uploading VQC and fidelity kernel at matched shots.",
      "rank_reason": "Ranked first as the cleanest, unconfounded quantum candidate with a directly testable measurement-efficiency claim, full gate-local noise (including readout gates), exact classical twin control, and minimal CPU cost."
    },
    {
      "id": "D2_A",
      "title": "Phase-Invariant Group-Sparse 1-Bit Compressed Sensing Surrogate on the Discrete Torus",
      "mechanism": "Construct the paired harmonic design matrix Phi(x) of (cos(w^T x), sin(w^T x)) for all non-zero antipodal integer frequency pairs w in (Omega_1 \\ {0}) / {+1, -1} where Omega_1 = {-1, 0, 1}^d (40 pairs for d=4, 364 pairs for d=6), matching the exact frequency lattice accessible to 1-layer Pauli-encoded VQCs with zero prior knowledge of interacting coordinates. Minimize phase-invariant Group-L1 (L2,1) regularized logistic loss using FISTA with exact 2D block soft-thresholding and Lipschitz step-size bound with adaptive restart. Tune lambda strictly inside 5-fold inner CV on the training split. Report explicitly that restricting to Omega_1 is a shared inductive bias with 1-layer Pauli-encoded VQCs rather than data leakage.",
      "pilot_setup": "Run on d=4 and d=6, N_train in {60, 120, 200}, N_val=100, 3 seeds, with 5-fold inner CV over an 8-point log-spaced lambda grid. Compare on identical splits against tuned raw RBF, tuned periodic RBF on (cos x, sin x), and isotropic L2 Fourier ridge on the identical Omega_1 basis. Pure NumPy/SciPy implementation; expected runtime under 1 second per seed on CPU.",
      "kill_if": "Discard as a superior classical surrogate if validation accuracy at d=6 and N_train <= 200 fails to exceed both tuned periodic RBF on (cos x, sin x) and isotropic L2 Fourier ridge on Omega_1 by at least 3 percentage points across 3 seeds.",
      "rank_reason": "Ranked second because it establishes the strongest fair classical dequantization ceiling on the exact Omega_1 lattice accessible to 1-layer Pauli-encoded VQCs, especially in the underdetermined d=6 regime."
    },
    {
      "id": "D2_C",
      "title": "Single-Batch Walsh-Hadamard Parity-Correlator Quantum Classifier with Fair Unentangled Control",
      "mechanism": "Prepare a shallow phase-encoding circuit U(x; theta) consisting of H^n, per-qubit RZ(x_q), a shallow CNOT entangling layer, and per-qubit RY(theta_q), then sample computational-basis bitstrings once per input with S shots. Apply the Fast Walsh-Hadamard Transform (FWHT) to the single S-shot histogram to extract all 2^n - 1 multi-qubit Z-parity expectations <Z_S> simultaneously (15 features for n=4, 63 for n=6) using O(N) total circuit evaluations. Train an L1/L2-regularized logistic readout on the noisy/finite-shot feature vector. Simulate gate-level single- and two-qubit depolarizing channels (p in {0.005, 0.01}, _noisy) via PennyLane default.mixed or NumPy density matrices. Mandatory critic safeguards: (1) before reporting results, verify exact-simulation least-squares R^2 of the target signal against the extracted features for the chosen theta, and (2) evaluate a fair unentangled control with per-qubit X/Y basis readout (adding RX or S gates) so entanglement is not confounded with a missing Y basis.",
      "quantum_rationale": "A shallow entangling layer prior to computational-basis readout maps multi-qubit phase correlations into simultaneously measurable Z-parity observables extracted via FWHT from a single S-shot batch per sample, avoiding the O(N^2) circuit cost of fidelity kernels and the multi-matching shot dilution at n=6.",
      "pilot_setup": "Run on n=4 and n=6 qubits, N_train=120, N_val=100, 3 seeds, with exact (shots=None), finite-shot (shots=256, 1024), and gate-level depolarizing noise (p=0.005, 0.01, _noisy). First compute exact-simulation target R^2 for the chosen theta. Compare on identical splits against: (1) fair X/Y-basis unentangled FWHT control, (2) 0-CNOT RY-only FWHT ablation, (3) naive 1-layer VQC, (4) tuned periodic RBF, and (5) D2_A classical surrogate. Log resources.json (qubits, depth, two-qubit gates, shots, and total circuit evaluations N_train + N_val).",
      "kill_if": "Discard as a useful quantum method if exact-simulation target R^2 of the FWHT feature span is inadequate for the chosen theta, OR if the entangled circuit fails to beat the fair X/Y-basis unentangled FWHT control by at least 5 percentage points in exact simulation, OR if validation accuracy drops below tuned periodic RBF at shots=1024 and p=0.01 (_noisy) on n=4 and n=6. Do not attribute any accuracy gap to entanglement unless the fair X/Y-basis unentangled control also loses.",
      "rank_reason": "Ranked third as a complementary O(N)-circuit single-batch quantum candidate that avoids 15-matching shot dilution at n=6, placed below D1_A and D2_A because its target representability depends on theta and requires the added X/Y-basis unentangled safeguard."
    }
  ],
  "dropped_candidates": [
    {
      "id": "D1_B",
      "title": "Sequential Probability Ratio Test (SPRT) Adaptive-Shot Inference for Quantum Classifiers",
      "reason": "Rejected by critic: threshold-based adaptive quantum inference with matched-budget controls already exists in prior work, the repeated standard-error check has an unspecified error rate, training-split calibration can fail to match the target average shot budget on held-out inputs, and repeated shot draws on a single split understate split-level uncertainty."
    },
    {
      "id": "D1_C",
      "title": "Mean-Field vs Two-Body Projected Quantum Kernel",
      "reason": "Rejected by critic: the proposed uniform Pauli settings and Bell readout omit mixed-axis two-body correlators such as X tensor Y, leaving the pairwise kernel underspecified, and connected correlations can arise in separable mixed states so the ablation cannot isolate entanglement."
    },
    {
      "id": "D2_B",
      "title": "Elementary-Symmetric (ANOVA) Torus Kernel with Noise-Matched Spectral Weighting",
      "reason": "Rejected by critic: redundant second classical surrogate over the same Omega_1 basis as D2_A within a 4-iteration budget; its noise-semigroup prediction clause relies on noisy quantum kernels that no accepted candidate constructs, Spearman correlation over 2 to 4 noise levels lacks statistical power, and its disjunctive kill criterion is too easy to pass."
    }
  ]
}
```
