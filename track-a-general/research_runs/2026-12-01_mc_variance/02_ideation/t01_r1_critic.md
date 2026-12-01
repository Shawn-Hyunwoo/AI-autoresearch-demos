SUMMARY:

Advance D1_B to the pilot. Reject D1_A because its pilot statistic can select the highest-variance estimator, and reject D1_C because its selection rule and equal-budget Sobol branch are underspecified. The supplied run history lists no discarded candidates.

DISCOVERY:

- **D1_A — reject.** The half-shift cancels the cosine term in `oscillatory_sum`, so there is a credible mechanism. The adaptive pilot, however, proposes measuring spread *within* each orbit. The equal-budget criterion is orbit size times the variance of the orbit **mean across independent base points**. A singleton has zero within-orbit spread even when plain MC has substantial variance. The fixed combined orbit is a useful control for the value of adaptation, but the stated kill criterion can pass without beating scrambled Sobol or either fixed single transformation. The oracle can diagnose selection errors at a separate budget. The claimed reuse bias also needs qualification: a fixed, unbiased pilot average combined with an independent, conditionally unbiased production average using fixed weights remains unbiased.
- **D1_B — accept.** The Reed–Muller masks cancel low-order reflection-parity components exactly, including pair interactions that global antithetic sampling retains. The product integrand gives an independent analytic variance check from the surviving terms. Rerunning the same orbit estimator with another seed would only check reproducibility. The equal-size random-mask control is practical and is most informative if it preserves complementary pairs, so both methods retain global antithetic cancellation. The main failure mode is measurable: fully even variation survives, and larger orbits leave fewer independent base points. Group-based projection estimators already exist. The contribution here is the empirical test of this mask design against global antithetic, scrambled Sobol, and LHS at equal cost. [Teng and Kang, *On Accelerating Monte Carlo Integration Using Orthogonal Projections*](https://link.springer.com/article/10.1007/s11009-021-09893-3)
- **D1_C — reject.** The proposal gives neither a computable diagnostic nor a decision rule. The proposed orbit spreads combine parity components, and even an accurate parity summary leaves the projection structure that drives Sobol and LHS performance unresolved. Spending part of a power-of-two budget on the diagnostic also leaves a non-power-of-two production budget for the Sobol branch, with no specified construction. Always-Sobol is a meaningful control, but the stated design cannot tell whether a loss came from the selector or from the Sobol budget split.

NEXT:

Pilot D1_B with the product integrand as the mechanism check and the coupled oscillatory holdout as the failure-regime check. Report holdout RMSE against full-budget scrambled Sobol even if the candidate clears its global-antithetic criterion. This was an analysis-only review. Runtime and empirical RMSE remain unverified.

VERDICT:

```json
{
  "verdicts": [
    {
      "id": "D1_A",
      "verdict": "reject",
      "reason": "Within-orbit spread can favor plain MC by construction, so the pilot cannot reliably select the lowest-variance group at equal cost."
    },
    {
      "id": "D1_B",
      "verdict": "accept",
      "reason": "Exact parity cancellation yields an independently checkable variance prediction, with a practical random-mask control and a measurable failure regime."
    },
    {
      "id": "D1_C",
      "verdict": "reject",
      "reason": "The diagnostic and decision rule are unspecified, and the remaining budget leaves the selected Sobol branch without a defined balanced design."
    }
  ]
}
```