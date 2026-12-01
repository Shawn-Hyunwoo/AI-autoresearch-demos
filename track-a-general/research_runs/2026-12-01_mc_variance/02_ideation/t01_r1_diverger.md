# Divergent proposals, Diverger 1 (Track A, lens: antithetic variates and stratified variance reduction)

All three candidates share one idea: an antithetic pair is the smallest case of averaging f over a group of symmetries of the unit cube. Which parts of f cancel depends on which group is used. For each coordinate j, split f into a part that is symmetric under the reflection u_j → 1−u_j ("even") and a part that changes sign under it ("odd"). Doing this for every coordinate gives f = Σ_S f_S, where S is the set of coordinates in which f_S is odd. Averaging over a group G removes f_S exactly when some element of G reflects an odd number of the coordinates in S.

- Global antithetic sampling uses G = {identity, reflect all coordinates}. It removes only the parts with |S| odd and keeps every part with |S| even, including the fully even part. That is the failure case listed in the survey's pitfalls.
- The candidates below pick the group (D1_A, D1_B) or pick the method (D1_C).
- Every point in every group orbit counts against n_samples. Budgets are powers of two (n = 2^m) so the scrambled Sobol baseline is not handicapped.

---

## D1_A: Budget-counted pilot choice among symmetry groups (reflection, half-shift, or both)

**Mechanism**
- Candidate maps on [0,1]^d, applied to all coordinates at once:
  - R(u) = 1 − u (reflection)
  - H(u) = (u + 1/2) mod 1 (half-period shift)
  - RH (reflection after shift)
- Candidate groups and their orbit sizes:
  - G0 = {I}
  - G_R = {I, R}
  - G_H = {I, H}
  - G_RH = {I, R, H, RH}, orbit size 4
- What each map cancels:
  - R cancels the odd part of each coordinate.
  - H cancels odd Fourier frequencies. Example: cos(2π(u+1/2)) = −cos(2πu), so the cosine term of `oscillatory_sum`, which R duplicates, is removed exactly by H.
  - For a linear function, the pair correlation is −1 under R and −0.5 under H. This is a hand calculation, not a measurement. It means the pilot should pick R on `smooth_product`.
- Procedure:
  1. Pilot: spend n0 = n/8 evaluations to estimate the within-orbit variance of each group. The pilot points are part of the budget.
  2. Pick the group with the smallest estimated variance per evaluation.
  3. Spend the remaining n − n0 evaluations on that group's orbits.
  4. Final estimate: average all evaluations, pilot included. Note that reusing the pilot points adds a small selection bias. Option (b) drops the pilot points from the final average to remove that bias, and both versions are reported.
- Implementation: about 25 lines of numpy in one script. The orbit is written out inline with `np.mod`.

**Difference from Known Approaches**
- Owen's local antithetic sampling and box folding reflect inside the boxes of a scrambled net. They do not choose between reflection and shift, and they make no choice based on data.
- Pairing by a cyclic shift is close to "rotation sampling" from older Monte Carlo literature. This survey did not verify that, so I do not claim the shift itself as new.
- The claim here is narrower: choosing among symmetry groups using a pilot whose cost is counted in the budget, and reporting the regimes where that choice fails.

**pilot_setup**
- Integrands:
  - `smooth_product` and `oscillatory_sum` at d ∈ {4, 16, 64}
  - the Genz oscillatory family cos(2πw + Σ c·x_i) with equal c ∈ {π, 2π, 4π} and phase w ∈ {0, 1/4, 1/8}, using its closed-form integral
- n = 2^12, 200 replicates for each RMSE, seeds 0–2.
- Holdout (never used for tuning n0 or the candidate set): c ∈ {3π, 6π}, w = 3/16, and d = 32.
- Runtime: a few seconds on CPU.

**kill_if**
- On the holdout set, the adaptive estimator's RMSE is not below the better of plain MC and global antithetic in at least 2/3 of configurations, or a fixed G_RH without a pilot matches it within the seed spread.
- Key falsifying controls:
  - G_RH fixed, no pilot. If it matches, the adaptation adds nothing.
  - An oracle that picks the best group using a separate, large budget. This measures how much the pilot loses.

**Failure risk**
- H creates a jump at the wrap-around point, which may cost accuracy on smooth integrands. The pilot should catch this; if it does not, that is a reported failure regime.
- At c = 4π, H keeps the even frequencies, so the expected gain disappears. This should be reported as a failure regime, not tuned away.
- Spending n/8 on the pilot is a loss whenever the choice is obvious.
- `oscillatory_sum` is additive, so the main claims must rest on the coupled Genz integrands.

---

## D1_B: Antithetic orbits coded by Reed–Muller codes (cancellation of interactions up to order t)

**Mechanism**
- Treat the reflection patterns as a group G = {coordinate sign masks}, a subspace of Z_2^d, instead of using only the all-coordinates mask.
- Take G to be the codewords of a binary linear code C. A component f_S survives averaging only when the indicator vector of S lies in the dual code C^⊥.
- So if C^⊥ has minimum distance > t, every component with 1 ≤ |S| ≤ t cancels exactly. Global antithetic is the special case C = {0, 1}, which cancels only components with |S| odd.
- Construction: the first-order Reed–Muller code RM(1, m) of length 2^m.
  - It has 2^(m+1) codewords and contains the all-ones word, so plain antithetic cancellation is kept.
  - Its dual is the extended Hamming code, with distance 4.
  - Every component with |S| ≤ 3 therefore cancels.
  - At d = 16 (m = 4), the orbit has 32 points.
- Procedure:
  - For each base point u ~ U[0,1]^d, evaluate f on the 32 reflected copies.
  - Use n/32 base points.
  - On every replicate, shuffle which coordinate is assigned to which code column, so no coordinate order is favored.
  - The generator matrix is built inline from the bits of the column index. Only numpy is needed.
- The theory gives a falsifiable prediction: Var = (1/M) · Var(Σ_{S ∈ C^⊥} f_S), where M is the number of base points. Running the same orbits with a different random seed estimates the surviving components, so predicted and measured RMSE can be compared directly.
- This is a transfer from coding theory and design of experiments. A strength-t orthogonal array of sign flips is used as an antithetic design, not as a set of strata.

**Difference from Known Approaches**
- Randomized orthogonal arrays and OA-based Latin hypercubes stratify the levels of each projection. Here the orthogonal array is placed on reflection signs around a random base point.
- Neither the stratification nor the scrambled-net structure is used.
- Owen's local antithetic sampling reflects inside small boxes. Here the reflections are global and code-structured, and which interaction orders cancel is known in advance.
- This combination does not appear in the survey's list. I did not search outside the survey, so I cannot say whether it exists elsewhere.

**pilot_setup**
- Same integrands as D1_A, plus a product-type integrand Π(1 + a(u_j − 1/2)) with a ∈ {0.5, 2}. Its exact integral is 1, and it has odd interactions of every order.
- d ∈ {8, 16, 64}. At d = 64, use RM(1, 6), giving 128-point orbits.
- n = 2^12 or 2^13, 200 replicates, seeds 0–2.
- Baselines: plain MC, global antithetic, scrambled Sobol (`random_base2`), LHS.
- Holdout: unseen values of a and Genz phases, and d = 32.

**kill_if**
- On the holdout integrands with real odd interactions of order 2–3, the RMSE is not clearly below global antithetic, or the measured variance disagrees with the code prediction by more than a factor of 2.
- Key falsifying control: random sign-mask orbits of the same size, with no code structure. If they match, the code structure is not doing the work.

**Failure risk**
- The fully even component f_∅ can never cancel, so in the pure-cosine Genz phase this method is at best equal to plain MC, scaled by orbit size. That case must be reported as the expected failure regime.
- Large orbits reduce the number of independent base points, which can increase variance when the surviving components are large.
- Shuffling coordinates on every replicate addresses the coordinate-ordering bias noted in the survey.
- On `smooth_product`, interactions shrink like 1/d. Gains over antithetic may then be near zero, and that should be reported honestly.

---

## D1_C: Cheap parity spectrum as a budget-counted method selector (analysis candidate)

**Mechanism**
- With n0 = n/16 evaluations, estimate the variance energy in a few buckets:
  - |S| odd vs even
  - low-order vs high-order
  - odd vs even Fourier frequency
- The estimates come from small orbits of D1_A and D1_B: the spread within each orbit and the differences between orbits.
- A fixed rule, written down before the experiment, maps this spectrum to one of {plain MC, antithetic, half-shift, RM orbit, scrambled Sobol, LHS}. The rest of the budget goes to the chosen method.
- This directly answers the research plan's question of when each method wins or loses, as a prediction made before the result is seen.

**Difference from Known Approaches**
- Adaptive QMC and VEGAS-style methods adapt sampling density or the control variate.
- This candidate instead chooses between classes of estimator using a symmetry-based diagnostic whose cost is counted.
- The survey's pitfall section says that measures of how irregular f is (Hardy–Krause variation) predict actual QMC error poorly. This candidate tests whether a parity diagnostic predicts better.

**pilot_setup**
- The union of the D1_A and D1_B integrand grids, giving about 30 configurations.
- n = 2^12, 100 replicates, seeds 0–2.
- The rule is fixed on the training grid. Holdout: a disjoint set of (c, w, a, d).

**kill_if**
- On the holdout set, the selector's RMSE is no better than "always use scrambled Sobol", or it picks the true best method less often than that rule.
- Key falsifying controls:
  - "always Sobol"
  - "always antithetic"
  - an oracle selector

**Failure risk**
- Spending n/16 on the diagnostic is a pure loss wherever Sobol wins anyway. At low d and with smooth f, Sobol will probably win, and that is an acceptable negative result.
- The rule must be frozen before the holdout run to avoid leakage.
- Sobol is compared only at n = 2^m.

---

Ranking if only one can go to the pilot: D1_B first, then D1_A, then D1_C. D1_B makes a falsifiable prediction (code structure → measured variance). D1_A is the cheapest. D1_C depends on the other two.

No files were written or run. All variance and correlation figures above are hand derivations or predictions, not measurements.
