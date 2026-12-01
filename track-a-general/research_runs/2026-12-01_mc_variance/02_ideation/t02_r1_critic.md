# Critic verdicts on D2_A, D2_B and D2_C (round 1, final)

## Issues shared by all three candidates

- **Holdout leakage.** Each control-variate dictionary contains, or almost contains, the exact functional form of the target integrands:
  - `oscillatory_sum` is in the span of D2_A's Legendre plus Fourier atoms.
  - `smooth_product = exp(θᵀu)` and the Genz oscillatory `cos(2πw₁ + cᵀu)` are exact ridge atoms in D2_C.

  A holdout drawn from the same families will inflate the wins. The plan requires unseen integrand instances, so the holdout needs at least one family outside every dictionary, such as Genz product-peak or corner-peak, or the Sobol' G-function.
- **Missing baseline.** None of the candidates includes Latin Hypercube Sampling (LHS), which the SoTA table lists. LHS is the natural reference on the additive `oscillatory_sum`, where it removes almost all main-effect variance.
- **Unbiasedness holds.** The leave-one-replicate-out argument is valid: the fitted control and gain come only from the other replicates, and the control has zero mean analytically. Reusing f-values from the training replicates also costs no extra evaluations, so the `n_samples` guard is respected.

## D2_A: cross-fitted OMP control variates with replicate-level gain shrinkage

**Plausibility: good.** Both in-repo integrands are close to additive, so additive Legendre and Fourier atoms should capture most of their variance.

**Main test.** The question is whether replicate-level shrinkage prevents the RQMC degradation that Hickernell, Lemieux and Owen (2005) describe, which happens when the control coefficient is fitted on pointwise i.i.d. variance. The pointwise-OLS control isolates exactly that, and the kill_if is concrete and measurable.

**Weaknesses:**
- The gain is calibrated from only 7 replicate means, so it will be very noisy. The James–Stein-style factor uses R−3, but only R−1 replicates are available for training.
- With K = min(8, d), OMP cannot pick all 16 to 32 cosine atoms of `oscillatory_sum`. Gains will be partial there.
- Splitting a single Sobol' net into 8 replicates costs a lot on smooth integrands. The 1.5× guard against single-net Sobol' is the right check for this.
- Novelty is modest: it combines Hickernell, Lemieux and Owen (2005) with sparse regression control variates. For an empirical study that maps regimes, this is acceptable.

**Verdict: accept.** Add LHS and one integrand family outside the dictionary to the pilot.

## D2_B: cross-fitted Nyström kernel control variates with a zero-mean ANOVA-Sobolev kernel

**The zero-mean derivation checks out.** B₂(|t|) = B₂({t}), which is periodic with zero mean. B₁ also integrates to zero. The product of factors (1 + a·k̃) therefore integrates to 1, and subtracting 1 gives 0.

**Weaknesses:**
- **The kill_if bar is too low.** Beating plain MC by 2× on `smooth_product` at d=16 proves nothing: that integrand is nearly linear in Σu, so a single linear control already passes.
- **The interaction claim is weak.** The kernel's selling point is all-order interactions, but the γ/d scaling shrinks the interaction terms as d grows. In the high-d regime it behaves close to an additive kernel.
- **Little new information.** It overlaps with kernel control functionals (Oates et al. 2017) and kernel quadrature that use an analytic kernel mean. It adds three tuning knobs (γ, λ, M), and on these integrands it is largely redundant with D2_A.

**Verdict: reject.**

## D2_C: control variates along a direction found by sliced inverse regression (SIR)

**The closed-form integrals are correct.** The sinc and exp-product formulas check out.

**The core premise is false.** The candidate says SIR finds ridge directions where Cov(u, f) = 0. SIR fits a direction from the average of u within slices of f.
- Take f = g(cᵀ(u − ½·1)) with g even. This is the even-phase Genz case, the plan's headline failure regime.
- Reflecting u → 1 − u leaves both f and the uniform density unchanged.
- So E[u | f] = ½·1 in every slice, and SIR returns no direction at all.

So SIR fails exactly where the candidate says it adds value. Where it does work (monotone or odd-phase cases), a plain least-squares direction Cov(u, f) would recover roughly the same θ. The proposal includes no least-squares-direction control, so the contribution of SIR cannot be isolated. The random-direction control is too weak to do that job.

**The kill_if is underspecified.** It does not fix the phase w₁, and the outcome swings from a pass in odd phase to a guaranteed failure in even phase.

**Verdict: reject.**

```json
{"verdicts": [
{"id": "D2_A", "verdict": "accept", "reason": "Plausible on the near-additive in-repo integrands; the pointwise-OLS control directly tests whether replicate-level shrinkage avoids the Hickernell-Lemieux-Owen RQMC degradation; kill_if is concrete, unbiasedness holds, and runs take seconds on CPU. Pilot should add an LHS baseline and a holdout integrand family outside the Legendre/Fourier dictionary."},
{"id": "D2_B", "verdict": "reject", "reason": "Kill bar is trivial (2x over plain MC on a nearly linear smooth_product); the gamma/d scaling makes the kernel close to additive at high d, which undercuts its all-order-interaction claim; overlaps with kernel control functionals / kernel quadrature and is largely redundant with D2_A while adding three tuning knobs."},
{"id": "D2_C", "verdict": "reject", "reason": "Core premise is false: for an even link around the cube center, symmetry under u -> 1-u forces every SIR slice mean to 1/2*1, so SIR fails exactly in the even-phase oscillatory regime it targets; where it works, a least-squares direction does the same and no such control is included; kill_if leaves the phase unspecified and the ridge dictionary hard-codes the test families' functional forms."}
]}
```
