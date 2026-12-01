Three candidates (D1_A to D1_C) follow. Two facts about the task shape all of them. I read them directly from `src/vqc_baseline.py:8-25`; nothing was run.

- **Target structure.** The 4-feature target is `cos(x0-x1)·cos(x2-x3)`. This expands into two Fourier modes, each with integer frequencies in {−1, 0, +1}. A single RY angle encoding on each qubit already covers that frequency set, so adding depth does not unlock any needed frequency. The 6-feature target adds `0.5·cos(x4-x5)` as a separate summed term, not as a factor.
- **Two-qubit identity.** Encode two qubits as RY(a)|0⟩⊗RY(b)|0⟩. Then ⟨ZZ⟩ = cos a·cos b and ⟨XX⟩ = sin a·sin b, so ⟨ZZ+XX⟩ = cos(a−b) and ⟨ZZ−XX⟩ = cos(a+b). In Bell-state probabilities, P(Φ+) − P(Ψ−) = cos(a−b)/2 and P(Φ−) − P(Ψ+) = cos(a+b)/2. Because XX and ZZ commute, a single Bell-basis measurement estimates both at once. A measurement made separately on each qubit cannot do this.

The repo's noise model is not usable as is. `vqc_baseline.py:71-74` applies one global damping factor, which leaves `sign(p0−0.5)` unchanged, so accuracy without shot noise cannot move. All candidates therefore share one replacement noise model:
- local depolarizing noise after every gate, with p ∈ {0, 0.005, 0.01};
- a batched NumPy density-matrix simulation (16×16 for 4 qubits, 64×64 for 6), which is cheap on CPU;
- finite shots ∈ {exact, 256, 1024}, sampled from the Born probabilities.

Shared classical baselines, all tuned with the same inner cross-validation budget:
- RBF on the raw coordinates;
- periodic RBF on (cos x, sin x);
- a ridge surrogate on integer Fourier frequencies in {−1, 0, 1}^n;
- the naive VQC;
- a 2-layer data re-uploading VQC as the quantum reference.

---

### D1_A — Bell-pair interferometric readout (entangled measurement as a shot-efficient feature estimator)

**Mechanism**
- **Circuit.** Encode RY(x_q) on every qubit. The encoding has no trainable gates.
- **Measurement.** A perfect matching M splits the qubits into disjoint pairs; there are 3 for n=4 and 15 for n=6. For each matching, measure every pair (i,j) in M in the Bell basis: apply CNOT i→j, then H on i, then measure Z.
- **Single-shot estimators.** For each pair, take u = 2·[Φ+] − 2·[Ψ−], an unbiased estimate of cos(x_i−x_j), and v = 2·[Φ−] − 2·[Ψ+], an unbiased estimate of cos(x_i+x_j).
- **Features.** For each matching, take every product of these over subsets of its pairs. That gives 8 features per matching for n=4 (24 in total) and 26 per matching for n=6. Without noise, the pairs are independent product states, so each single-shot product is unbiased for the matching product of cosines.
- **Classifier.** Ridge or logistic regression on the shot-averaged features. The weights are learned, so neither the matching nor the choice between sum and difference phases is hardcoded.
- **Shots.** S shots per sample, split evenly across matchings.
- **Noise.** Depolarizing noise shrinks each feature by a fixed factor. The learned weights absorb that scale.

**Quantum rationale.** ZZ and XX commute, so one entangled Bell measurement samples both at once in a bounded single shot from {−2, 0, 2}. Measuring each qubit separately would need two bases and roughly double the variance at a fixed shot budget. This is a measurement-efficiency rationale, not a claim about expressive power.

**Difference from Known Approaches**
- A standard projected quantum kernel (PQK) projects onto one-qubit reduced density matrices. Here the projection is onto two-qubit Bell-basis populations.
- No layers are added and no hyperparameters are swept. The novelty is in the measurement design (choosing which joint observables to read out in one shot), not in the ansatz.

**Pilot setup**
- n = 4; N_train = 200, N_val = 100; 3 seeds.
- Shots ∈ {256, 1024, exact}; p ∈ {0, 0.01}.
- `resources.json`: depth 3 (encoding, CNOT, H); n/2 two-qubit gates per matching, times the number of matchings; shots counted per matching and in total.
- Expected runtime under 10 s.

**kill_if**
- At shots = 256, accuracy is not at least 2 percentage points (pp) above the local-measurement ablation over 3 seeds. That ablation is the same 24 features estimated separately from Z-basis and X-basis shots, with the same total shots.
- The decisive control is the exact classical twin: the same 24 features computed in closed form. The quantum model cannot beat it. What gets reported is how many shots it needs to come within 1 pp of the twin, compared with the re-uploading VQC and a fidelity kernel at matched shots.

**Failure risks**
- **Suspected of being built for the target.** Mitigations: all matchings plus both sum and difference phases are included, with learned weights. The 6-qubit task, where the third pair adds rather than multiplies, is included. The tuned periodic RBF and the Fourier surrogate are required baselines.
- **Classical surrogate equivalence.** This is accepted up front, since the model is classically simulable by construction. The claim is limited to sampling cost.
- **Entanglement may be unnecessary.** This concern from Bowles et al. is exactly what the kill criterion tests.

---

### D1_B — Sequential probability ratio test (SPRT) adaptive-shot inference for quantum classifiers (Wald sequential analysis applied to readout)

**Mechanism**
- **Procedure.** For each test sample, draw shots in batches of 32. Keep a running estimate of the score m and its standard error. Stop once |m − τ| > z·se or once the shot cap of 4×S̄ is reached.
- **Budget matching.** z is calibrated on the training split only, so that the average shots per sample equals the target S̄ ∈ {256, 1024}.
- **Models.** Apply this to two classifiers:
  - a 2-layer re-uploading VQC, trained without shot noise by batched NumPy statevector simulation;
  - the D1_A readout.
- **Why it should help.** Shot noise only flips predictions near the decision boundary. The test spends few shots on confident samples and moves budget to samples near the margin.
- **Prediction.** Depolarizing noise shrinks every margin by roughly (1−p)^(gates on the light cone), meaning the gates that can affect the measured qubit. The gain over fixed shots should therefore grow with p.

**Quantum rationale.** Shot noise is intrinsic to estimating a quantum expectation value. Adapting the number of measurements at inference time matters only for sampled models. Classical baselines have no counterpart.

**Difference from Known Approaches.** iCANS and SPSA allocate shots to gradients during training. This candidate allocates shots per sample at inference, with a stopping rule, which the survey did not list.

**Pilot setup**
- n = 4; average shots S̄ = 256; p ∈ {0, 0.01}; 3 seeds.
- Each seed gets 20 independent shot-noise repetitions, because with only 100 validation samples, 1 pp is a single sample.
- `resources.json` records the average and maximum shots per sample.
- Expected runtime under 30 s.

**kill_if**
- At matched average shots, accuracy minus fixed-shot accuracy is below 1 pp, or its 95% confidence interval across seeds and repetitions includes 0.
- Controls: the same model with fixed S̄ shots, and the same model without shot noise as the upper bound.

**Failure risks**
- **Tuning leaks to validation.** z must be tuned on training data only.
- **Gain may be too small to see.** If the model is already near the no-shot-noise limit at 1024 shots, the gain disappears. That is why the pilot uses 256.
- **Only a protocol.** This does not change the comparison with classical models. It only narrows the gap that finite shots open.

---

### D1_C — Mean-field vs two-body projected quantum kernel (a dequantization audit plus a pair-level PQK)

**Mechanism**

*Step 1, the audit.* Under product RY encoding, each one-qubit reduced density matrix has Bloch vector (sin x_q, 0, cos x_q). The Huang-style PQK built on these is therefore exactly an RBF kernel on (cos x, sin x), with the same γ: the classical periodic RBF.
- Verify this empirically by checking that predictions agree to 100% without shot noise.
- Then measure how shots and noise degrade the PQK relative to its exact classical twin.

*Step 2, the proposal.* Add a single re-uploading block with a CZ ring and fixed random angles. Build a two-body PQK from all pairwise two-qubit reduced density matrices, which means 9 Pauli expectations per pair: 54 features for n=4 and 135 for n=6. Estimate them from 3 global Pauli settings or from Bell-basis data. The outer kernel is a tuned RBF.

*Ablations.*
- Connected correlators only (⟨PP⟩ − ⟨P⟩⟨P⟩). These vanish without entanglement, which makes this the check on whether entanglement contributes.
- Mean-field features only.

**Quantum rationale.** The entangling layer creates two-body correlations that the one-qubit projection discards. If entanglement contributes anything here, the two-body projection is the smallest readout that can show it.

**Difference from Known Approaches.** Standard PQK uses one-qubit reduced density matrices. This candidate adds (a) an exact identity showing that this PQK is the periodic RBF on this task, and (b) a two-body projection with an ablation that separates out the connected correlations.

**Pilot setup**
- n = 4; shots ∈ {exact, 1024}; p ∈ {0, 0.01}; 3 seeds.
- `resources.json`: depth about 5, 4 CZ gates, 3 measurement settings × shots.
- Expected runtime under 20 s.

**kill_if**
- Without shot noise, the two-body PQK is not more accurate than the tuned periodic RBF, and the connected-only ablation is at chance or below the mean-field ablation. Either way, entanglement adds nothing and the pair-level projection is redundant.
- Decisive controls: the tuned periodic RBF and the Fourier surrogate.

**Failure risks**
- **Kernel concentration and broken positive semi-definiteness under shots.** The outer RBF works on estimated features rather than on a fidelity Gram matrix, which sidesteps loss of positive semi-definiteness. Feature variance still grows as 1/shots.
- **The audit result is near-certain.** Only Step 2 is a real experiment. If it fails, report the audit as the result: on this task, the standard PQK is a classical periodic kernel.

---

**Suggested priority:** D1_A > D1_B > D1_C. D1_A and D1_B can share a single pilot script.

Each candidate makes a narrow claim about measurement or shot efficiency, or about where a quantum model's accuracy comes from. None claims better accuracy than classical models, because the task's frequency content is already covered by classical periodic baselines.

No files were written or run. The identities above are derived by hand and still need a numerical check in the pilot.
