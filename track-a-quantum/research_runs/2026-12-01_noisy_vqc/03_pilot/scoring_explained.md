**Summary**
- Evaluates quantum and classical binary classifiers on 4-qubit and 6-qubit periodic phase-correlation tasks using classification accuracy across 12 combinations of training size, shot budget, and depolarizing noise.
- Matches the research plan's metric and guard contract, with four concrete gaps in pilot baseline coverage, qubit validation, 6-qubit shot coverage, and self-reported noise compliance.

**Core Evaluation Criteria**
- Evaluation data: uses the repository's periodic phase-correlation generator on 4 and 6 features, with a shared 200-sample noisy training pool (5% label flips, sliced to 60, 120, or 200 samples) and two disjoint 100-sample clean test sets (main test and held-out final test) with zero label flips so the optimal Bayes rule scores 1.0.
- Regimes: 8 four-qubit regimes (exact, 256, and 1024 shots; depolarizing rates 0, 0.005, and 0.01; training sizes 60, 120, and 200) and 4 six-qubit regimes (1024 shots; depolarizing rates 0 and 0.01; training sizes 60, 120, and 200).
- Score and direction: classification accuracy (fraction of exact 0/1 label matches on the 100 test examples), higher is better.
- Guard and fairness: rejects a submission if the prediction output is unreadable, the regime mismatches, test IDs are missing, extra, or duplicated, labels are not integer 0 or 1, optional scores are non-finite, model type is undeclared, or a quantum model omits valid circuit resources (qubits, depth, two-qubit gates, and the regime's exact shot count). All models in a regime share identical training and test inputs.

**Issues to Check**
- Pilot check gap: the pilot plan requires verifying both the naive 1-layer variational quantum classifier and the classical RBF kernel baseline, but the gate test only runs the analytic Bayes rule and the naive 1-layer variational quantum classifier.
- Missing qubit-count match: the scorer checks only that a quantum submission reports at least 1 qubit rather than matching the regime's 4 or 6 qubits.
- Incomplete 6-qubit ablation: 6-qubit regimes omit exact (infinite-shot) and 256-shot settings, so finite-shot error cannot be isolated from gate noise at 6 qubits.
- Self-reported quantum constraints: circuit resources, model type, and gate-level depolarizing noise are trusted as reported rather than verified against execution, so global damping or mislabeled runs can pass the guard.
