## 토론 1: diverger claude/opus ↔ critic codex/sol

### 1회차 발산자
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


### 1회차 비평자
SUMMARY: Advance D1_A. Its pilot can test whether Bell readout improves held-out accuracy at the same total shot budget. D1_B leaves that budget comparison unresolved, and D1_C cannot measure its proposed feature set with the stated readout. There are no prior discarded candidates to compare against.

DISCOVERY:

- **D1_A — accept.** Bell readout jointly estimates the commuting \(XX\) and \(ZZ\) observables. The included phase features contain the generator’s signal, which makes the approach plausible and gives it a strong task-specific inductive bias. The exact classical twin controls for that bias. The matched-shot local control can construct the same features by estimating pair means in the X and Z bases and multiplying across disjoint pairs. Its estimator variance may differ from Bell readout’s, so the pilot should measure the accuracy gap directly. Gate-local noise can attenuate \(XX\) and \(ZZ\) differently, which makes the noisy comparison consequential. This pilot tests measurement efficiency alongside the periodic RBF and Fourier baselines. [Dataset generator](<repo>/src/vqc_baseline.py:15)
- **D1_B — reject.** Spending more shots near the decision boundary is plausible, and the fixed-shot version of the same classifier is the right control. Prior work already tests threshold-based adaptive quantum inference with matched-budget controls. The proposed repeated standard-error check is a stopping heuristic whose error rate is unspecified. Training calibration can miss the target average on held-out inputs, and repeated shot draws on the same split measure only within-split variation. The stated kill rule can therefore reward extra shots or overstate confidence in a small accuracy gain. [Adaptive-shot inference preprint](/https://arxiv.org/html/2610.05835v1#S3.SS6)
- **D1_C — reject.** The product-RY mean-field identity gives an exact classical periodic RBF reference. The proposed uniform Pauli settings and Bell readout omit mixed-axis correlators such as \(X\otimes Y\), leaving the pairwise kernel underspecified. Connected correlations can also occur in separable mixed states. The kill rule can compare predictive accuracy, but its ablations cannot attribute a gain to entanglement.

NEXT: For D1_A, use the same held-out examples and total shots for both readouts, include measurement gates in the noise model, and apply the proposed accuracy cutoff to the paired results. This was a desk review. No files changed, and runtime and accuracy remain unverified.

VERDICT:

```json
{"verdicts":[{"id":"D1_A","verdict":"accept","reason":"The matched-shot local readout and exact classical twin make the measurement-efficiency claim directly testable."},{"id":"D1_B","verdict":"reject","reason":"The pilot leaves realized held-out shot matching and split-level uncertainty unresolved, so its kill rule cannot reliably establish an accuracy gain at equal cost."},{"id":"D1_C","verdict":"reject","reason":"The specified readout omits mixed-axis features, and the connected-correlation ablation cannot isolate entanglement."}]}
```

### 최종 판정
- D1_A: accept (1회차) The matched-shot local readout and exact classical twin make the measurement-efficiency claim directly testable.
- D1_B: reject (1회차) The pilot leaves realized held-out shot matching and split-level uncertainty unresolved, so its kill rule cannot reliably establish an accuracy gain at equal cost.
- D1_C: reject (1회차) The specified readout omits mixed-axis features, and the connected-correlation ablation cannot isolate entanglement.


## 토론 2: diverger agy/neon ↔ critic claude/opus

### 1회차 발산자
### Candidate Proposals (Diverger 2: Classical Fourier Surrogate and Falsification Control Perspective)

---

#### `D2_A`
- **title**: Phase-Invariant Group-Sparse 1-Bit Compressed Sensing Surrogate on the Discrete Torus
- **mechanism**:
  - **Mathematical structure**: Abstract the periodic phase-correlation task on `[0, 2*pi)^d` as 1-bit compressed sensing on a Bounded Orthonormal System (the discrete integer Fourier lattice `Omega_1 = {-1, 0, 1}^d`, matching the exact frequency support of 1-layer Pauli-encoded VQCs). In `src/vqc_baseline.py`, the true signal has only 2 active real cosine modes out of 81 (`d=4`) and 3 active modes out of 729 (`d=6`), while `N_train <= 200` places `d=6` firmly in the underdetermined regime (`N_train < 3^6`).
  - **Implementation (NumPy/SciPy only)**: Construct the paired harmonic design matrix `Phi(x)` of `(cos(w^T x), sin(w^T x))` for all non-zero antipodal frequency pairs `w in (Omega_1 \ {0}) / {+1, -1}` (40 pairs for `d=4`, 364 pairs for `d=6`, zero prior knowledge of which coordinates interact). Minimize the phase-invariant Group-L1 (L2,1) regularized logistic loss:
    `L(a, b, c) = (1/N) sum_i log(1 + exp(-y_i (c + sum_w (a_w cos(w^T x_i) + b_w sin(w^T x_i))))) + lambda sum_w sqrt(a_w^2 + b_w^2)`
    using FISTA (accelerated proximal gradient) with exact 2D block soft-thresholding `prox(u_w) = max(0, 1 - eta*lambda / ||u_w||_2) u_w`. Because the target is a sign function with 5% label flips, logistic loss avoids the outlier sensitivity of squared loss, and the L2,1 group norm enforces frequency sparsity without biasing toward cosine over sine. Tune `lambda` strictly inside training-fold cross-validation.
- **Difference from Known Approaches**: Known classical Fourier surrogates (Schreiber et al., arXiv:2206.11740; Landman et al., arXiv:2210.13200; Sweke et al., arXiv:2309.11647; Tompkins & Ramos, arXiv:1805.04982) rely on continuous Random Fourier Features (RFF) or isotropic L2 ridge regression. Continuous RFF wastes capacity on non-integer frequencies that break `2*pi`-periodicity, while L2 Fourier ridge spreads variance isotropically across all 729 modes at `d=6` when `N_train <= 200`. Group-sparse 1-bit compressed sensing on the exact discrete torus lattice achieves sparse harmonic recovery in the `N < P` regime and provides a strict dequantization ceiling on the same frequency set accessible to Pauli-encoded VQCs.
- **pilot_setup**: `d=4` and `d=6`, `N_train in {60, 120, 200}`, `N_val = 100`, 3 seeds, 5-fold inner CV over a log-spaced grid of 8 `lambda` values. Compare directly against tuned raw RBF, tuned periodic RBF on `(cos x, sin x)`, and isotropic L2 Fourier ridge on the identical `Omega_1` basis. Runtime is under 1 second per seed on CPU.
- **kill_if**: Discard `D2_A` as a superior classical surrogate if its validation accuracy at `d=6, N_train <= 200` fails to exceed both tuned periodic RBF on `(cos x, sin x)` and isotropic L2 Fourier ridge on `Omega_1` by at least 3 percentage points across 3 seeds.
- **Failure risks**:
  - *Over-regularization or slow FISTA convergence*: Mitigated by Lipschitz step-size bound `1 / (0.25 * ||Phi||_2^2 / N)` and adaptive restart.
  - *Pitfall avoidance (unfair tuning / Fourier triviality)*: `lambda` is tuned strictly inside the training fold on a budget matched to classical RBF and quantum candidates; the model uses the full `Omega_1` lattice with no knowledge of the target interaction pairs, preventing data leakage while directly testing whether any quantum candidate beats sparse classical harmonic recovery.

---

#### `D2_B`
- **title**: Elementary-Symmetric (ANOVA) Torus Kernel with Noise-Matched Spectral Weighting
- **mechanism**:
  - **Mathematical structure**: Transfer functional ANOVA and noise-semigroup harmonic analysis on the torus `T^d` (analogous to the Bonami-Beckner / Ornstein-Uhlenbeck semigroup). Define the per-coordinate rank-2 circular kernel `z_j(x, x') = cos(x_j - x'_j) = cos(x_j)cos(x'_j) + sin(x_j)sin(x'_j)`. Its `w`-th elementary symmetric polynomial:
    `K_w(x, x') = e_w(z_1, ..., z_d) = sum_{1 <= j_1 < ... < j_w <= d} prod_{r=1}^w cos(x_{j_r} - x'_{j_r})`
    is strictly positive semidefinite (Schur product theorem) and its RKHS is the exact span of all integer Fourier modes of Hamming weight `||w||_0 = w` (dimension `C(d, w) 2^w`). Crucially, all `K_0, ..., K_d` are computed simultaneously in `O(d^2)` operations per sample pair via the dynamic programming recurrence `e_w^(j) = e_w^(j-1) + z_j e_(w-1)^(j-1)`, without ever forming the `3^d` explicit basis.
  - **Implementation (NumPy/SciPy only)**: Form the order-weighted kernel `K_alpha(x, x') = sum_{w=0}^d alpha_w K_w(x, x')` (`alpha_w >= 0`) and solve kernel ridge / logistic classification. Use two controlled variants: (1) **Learned ANOVA weights**, where the `d+1` non-negative weights `alpha_w` are fitted on the training fold via centered Kernel Target Alignment (non-negative least squares via `scipy.optimize.nnls`, 5 to 7 parameters total), and (2) **Depolarizing-Semigroup Control**, where `alpha_w = (1 - p_eff)^w` explicitly models how local depolarizing noise attenuates weight-`w` Pauli/Fourier modes (such as the weight-4 target `cos(x_0 - x_1) cos(x_2 - x_3)`) exponentially faster than weight-2 modes.
- **Difference from Known Approaches**: Known periodic kernels (Tompkins & Ramos, arXiv:1805.04982; periodic RBF `exp(-gamma sum_j (1 - cos(x_j - x'_j)))`) tie all interaction orders together through a single bandwidth `gamma` whose Fourier spectrum decays via modified Bessel functions, causing either under-weighting of weight-4 interactions (small `gamma`) or kernel concentration (large `gamma`). The Elementary-Symmetric ANOVA Torus Kernel decouples Hamming interaction orders `w = 0..d` in `O(d^2)` time, remains strictly PSD, and serves as both a strong classical kernel and an analytical falsification model for local depolarizing noise on quantum kernels.
- **pilot_setup**: `d=4` and `d=6`, `N_train in {100, 200}`, `N_val = 100`, 3 seeds. Tune ridge regularization `reg` via 5-fold inner CV; fit `alpha_w` strictly inside each training fold. Evaluate the depolarizing-semigroup curve `alpha_w = (1 - p_eff)^w` across `p_eff` matched to gate-level `p in {0.0, 0.005, 0.01}` to test whether it predicts the accuracy drop of noisy quantum kernels.
- **kill_if**: Discard `D2_B` if the learned ANOVA Torus Kernel neither outperforms tuned periodic RBF on `(cos x, sin x)` at `d=4, 6` nor correlates monotonically (Spearman rho > 0.8) with the weight-4 vs. weight-2 degradation of noisy quantum kernels under gate-level depolarizing noise `p in [0.005, 0.02]`.
- **Failure risks**:
  - *Overfitting `alpha_w` on small `N_train`*: Mitigated because `alpha_w` has only `d+1 <= 7` non-negative parameters regularized by simplex normalization (`sum_w alpha_w = 1`) and fitted strictly inside CV folds.
  - *Pitfall avoidance (kernel concentration, PSD indefiniteness, and naive global damping)*: Unlike empirical finite-shot quantum Gram matrices (Bhalgami, arXiv:2610.42029), `K_alpha` is guaranteed PSD by construction; unlike the starter baseline's global damping factor `(1 - p)^n` in `src/vqc_baseline.py`, the semigroup parameterization `alpha_w = (1 - p_eff)^w` captures differential weight-dependent attenuation that actually alters the decision boundary.

---

#### `D2_C`
- **title**: Single-Batch Walsh-Hadamard Parity-Correlator Quantum Classifier with Unentangled Falsification Control
- **mechanism**:
  - **Mathematical structure**: Bridge quantum parity readout and classical Walsh-Hadamard harmonic analysis. Instead of measuring only `Z_0` (naive VQC in `src/vqc_baseline.py`, 1 effective parameter), `O(N^2)` fidelity overlaps (FQK, prone to shot concentration and indefinite Gram matrices), or `3n` Pauli bases (PQK), prepare a shallow phase-encoding circuit `U(x; theta)` (`H^n -> prod_q R_Z(x_q) -> shallow CNOT entangler -> prod_q R_Y(theta_q)`) and sample bitstrings `b in {0, 1}^n` in the computational basis once per input using `S` shots.
  - **Implementation (PennyLane or Qiskit + NumPy)**: From a single `S`-shot histogram `p_hat(b | x)`, apply the Fast Walsh-Hadamard Transform (FWHT) to extract all `2^n - 1` multi-qubit `Z`-parity expectations `mu_hat_S(x) = <Z_S>` simultaneously (15 features for `n=4`, 63 features for `n=6`) with zero additional circuit evaluations. Train a classical L1- or L2-regularized logistic readout directly on the noisy/finite-shot feature vector `mu_hat(x)` (optionally keeping `theta` fixed at a shallow symmetric setting or optimizing a handful of shared angles via SPSA / coordinate search on the training fold). Simulate realistic **gate-level** single- and two-qubit depolarizing channels (`p in {0.005, 0.01}`, `_noisy`) via PennyLane `default.mixed` or density-matrix evolution in NumPy, rather than the starter baseline's global probability damping. Log full `resources.json` (`n_qubits`, `depth`, `two_qubit_gates`, `shots`, plus total circuit evaluations `N_train + N_val`).
- **quantum_rationale**: A shallow entangling layer before computational-basis measurement rotates multi-qubit phase differences `cos(x_i - x_j)` into simultaneously observable `Z`-parity correlators extracted via FWHT from a single `S`-shot batch per sample, avoiding the `O(N^2)` circuit cost and Gram matrix indefiniteness of fidelity quantum kernels.
- **Difference from Known Approaches**: Standard VQCs read out a single local observable (requiring deep re-uploading layers), PQKs measure `3n` separate 1-qubit reduced density matrices (losing direct multi-qubit parity observables and requiring `3n` circuits per sample), and FQKs require `O(N^2)` circuits and PSD repair (Hubregtsen et al., arXiv:2105.02276; Bhalgami, arXiv:2610.42029). Using FWHT on a single computational-basis shot batch extracts all weight-`k` parity correlators in `O(N)` circuits and pairs directly with a 0-CNOT unentangled ablation to isolate entanglement's true contribution.
- **pilot_setup**: `n=4` and `n=6` qubits, `N_train = 120`, `N_val = 100`, 3 seeds; exact (`shots=None`), finite-shot (`shots=256, 1024`), and gate-level depolarizing noise (`p=0.005, 0.01`, `_noisy`). Mandatory controls on identical splits: (1) 0-CNOT unentangled circuit with identical FWHT readout, (2) naive 1-layer VQC, and (3) `D2_A` / `D2_B` classical surrogates. Emit `resources.json` for every quantum configuration.
- **kill_if**: Discard `D2_C` as a useful quantum method if the entangled circuit fails to beat its own 0-CNOT unentangled FWHT ablation by at least 5 percentage points in exact simulation, OR if its accuracy drops below tuned periodic RBF at `shots=1024, p=0.01` (`_noisy`) on `n=4` and `n=6`.
- **Failure risks**:
  - *High variance of high-weight parity correlators under finite shots and gate noise*: Each `<Z_S>` has shot variance `<= 1/S` while gate noise damps weight-`|S|` correlators exponentially; mitigated by L1/L2 shrinkage in the classical readout trained under matched shot/noise statistics and by keeping circuit depth minimal (1 entangling layer).
  - *Pitfall avoidance (unnecessary entanglement, naive global damping, misleading runtime)*: Directly addresses Bowles et al. (arXiv:2403.07059) and Kim et al. (arXiv:2605.11213) via the mandatory 0-CNOT ablation; replaces `vqc_baseline.py`'s sign-preserving global damping with gate-level depolarizing noise; separates shot noise (`shots=256, 1024`) from gate noise (`p=0.005, 0.01`) in ablations; and reports exact circuit evaluation counts alongside `resources.json`.


### 1회차 비평자
# Critique of Diverger 2's candidates (round 1, final verdicts)

I tried to run a quick numpy check of D2_C's feature span, but the permission mode denied it. The D2_C analysis below is therefore an analytic argument and has not been checked numerically. A pilot can check it in seconds.

## D2_A: group-sparse logistic regression on the Ω₁ = {-1,0,1}^d Fourier lattice

**Plausibility: high.** The target is cos(x0−x1)·cos(x2−x3) = ½[cos(x0−x1+x2−x3) + cos(x0−x1−x2+x3)]. Both frequencies lie in Ω₁. At d=6 the extra 0.5·cos(x4−x5) term also lies in Ω₁. The target is therefore exactly 2 or 3 active cosine pairs, and sign(signal) is the best possible classifier (Bayes rule). A sparse logistic model in this basis should come close to the 0.95 ceiling. At d=6, N≤200 is fewer samples than the 364 candidate frequency pairs, which is the regime where sparsity should help over L2 ridge and periodic RBF.

**Differentiation and pitfalls:**
- This is the train-fitted Fourier surrogate that the pitfalls section asks for.
- It uses the same frequency set a single-angle-encoded VQC can reach. That makes it a fair dequantization ceiling: the best accuracy a classical model gets on the frequencies the quantum model can use.
- It needs no knowledge of which coordinates interact.
- One caveat: choosing Ω₁ is itself an inductive bias that matches the data generator. The report should state that plainly. The same bias also favours the quantum encodings, so it is not leakage.

**Kill criterion:** concrete and measurable, a 3 percentage-point (pp) margin at d=6 over periodic RBF and L2 Fourier ridge, across 3 seeds. Cost is under a second per run. Even if the kill fires, the L2 ridge it was compared against remains useful as a control.

## D2_B: ANOVA torus kernel built from elementary symmetric polynomials

**The kernel itself is sound.** It is positive semidefinite by the Schur product theorem, each order w spans the modes of Hamming weight w, and the O(d²) recurrence is correct.

**Why it doesn't add enough:**
- **Mostly redundant with D2_A.** It is a second classical surrogate over the same Ω₁ basis, and the iteration budget is only 4. Fitting its order weights by kernel-target alignment will mostly just pick out order 4 (plus order 2 at d=6). It answers the same question D2_A answers.
- **The noise-prediction half is not testable here.**
  - Its kill_if needs noisy quantum *kernels*, and none of this diverger's candidates builds one (D2_C is a parity-feature classifier).
  - A Spearman ρ > 0.8 computed over 2–4 noise levels in p ∈ [0.005, 0.02] carries almost no statistical meaning.
  - The mapping α_w = (1−p)^w assumes Pauli weight equals Fourier Hamming weight. That only holds for unentangled product encodings.
- **The kill_if is too easy to pass.** It reads "neither … nor", so either clause alone saves the candidate.

## D2_C: single-batch Walsh-Hadamard parity-correlator classifier

**Plausibility: mixed. The stated quantum rationale is partly wrong.**

**What the features are.** The circuit is H, then RZ(x), then CNOTs, then RY(θ), then a Z-basis measurement. CNOT is a Clifford gate (it maps Pauli strings to Pauli strings). On the phase-encoded product state, single-qubit expectations are I→1, X→cos x_q, Y→sin x_q, Z→0. So every parity feature is a fixed linear combination of trig monomials ∏_{q∈S} cos/sin(x_q).

**What follows from that:**
- The features can be computed classically in closed form. The model is dequantized by construction, meaning its exact output can be reproduced classically. Quantum execution adds only shot and gate noise, so at best it matches a classical trig-feature model on a subset of D2_A's basis.
- **The entanglement ablation is confounded.**
  - Without CNOTs, an RY-then-Z readout touches only X and Z per qubit. The features are then pure cos-products. The target is not even in each x_q separately (flipping x0 → −x0 changes it), so it cannot be represented.
  - With CNOTs, X_c Z_t conjugates to ±Y_c Y_t, so sin·sin terms can appear depending on θ.
  - Any "entangled beats unentangled by ≥5 pp" result would therefore measure the missing Y basis, not entanglement. A fair unentangled control needs per-qubit X/Y basis choice, for example adding an RX or S gate.
  - At θ = π/2 on every qubit, the entangled and unentangled feature sets are the same set up to a permutation (CNOT maps X-strings onto X-strings), so the gap is exactly 0.
- **Representability depends on θ.** With fixed θ and only 2ⁿ−1 features, whether the four target monomials (c0c1c2c3, c0c1s2s3, s0s1c2c3, s0s1s2s3; c = cos, s = sin) fall in the feature span is not guaranteed. An exact-simulation least-squares fit, R² of the target against the features, checks this in seconds.

**Why accept anyway:**
- It is cheap: O(N) circuits and one shot batch per input.
- It covers what the evaluation contract and the spec ask of a quantum candidate: gate-level depolarizing noise kept separate from shot noise, `resources.json`, and circuit-evaluation counts.
- A clean "no advantage over D2_A" outcome is an acceptable result under the spec.

**Conditions for the builder and the auditors:**
1. Before reporting any result, compute the exact-simulation R² of the target against the features for the chosen θ.
2. Add an unentangled control with an X/Y basis readout.
3. Do not read any entangled-vs-unentangled gap as an entanglement effect unless that fair control also loses.

```json
{"verdicts": [
{"id": "D2_A", "verdict": "accept", "reason": "Target is exactly 2-3 active cosine pairs in the Ω₁ lattice, so group-sparse logistic regression is the strongest fair classical ceiling on the same frequencies a 1-layer Pauli-encoded VQC can reach; cheap, tuned inside CV, and its kill_if is concrete and measurable."},
{"id": "D2_B", "verdict": "reject", "reason": "Redundant second classical surrogate over the same Ω₁ basis as D2_A within a 4-iteration budget; its noise-prediction clause needs noisy quantum kernels no candidate here produces, Spearman over 2-4 noise levels means little, and the disjunctive kill_if is too easy to pass."},
{"id": "D2_C", "verdict": "accept", "reason": "Cheap quantum candidate that covers gate-level noise, shots and resources.json, but its features are classically computable trig monomials and its 0-CNOT ablation confounds entanglement with the missing Y basis; the builder must check exact-simulation target R² for the chosen θ and add an unentangled control with an X/Y basis readout before any entanglement claim."}
]}
```


### 최종 판정
- D2_A: accept (1회차) Target is exactly 2-3 active cosine pairs in the Ω₁ lattice, so group-sparse logistic regression is the strongest fair classical ceiling on the same frequencies a 1-layer Pauli-encoded VQC can reach; cheap, tuned inside CV, and its kill_if is concrete and measurable.
- D2_B: reject (1회차) Redundant second classical surrogate over the same Ω₁ basis as D2_A within a 4-iteration budget; its noise-prediction clause needs noisy quantum kernels no candidate here produces, Spearman over 2-4 noise levels means little, and the disjunctive kill_if is too easy to pass.
- D2_C: accept (1회차) Cheap quantum candidate that covers gate-level noise, shots and resources.json, but its features are classically computable trig monomials and its 0-CNOT ablation confounds entanglement with the missing Y basis; the builder must check exact-simulation target R² for the chosen θ and add an unentangled control with an X/Y basis readout before any entanglement claim.
