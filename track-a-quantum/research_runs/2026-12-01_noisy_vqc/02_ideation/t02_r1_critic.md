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
