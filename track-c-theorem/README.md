# toy_theorem_bound

Small mathematical verification repository for Track C theorem proving and counterexample hunting demos.

Provides basic float64 utilities (`src/spectrum_utils.py`) to compute the normalized trace `mu = tr(A)/n` and log-determinant Jensen gap `log(mu) - (1/n) * log det(A)` for symmetric positive definite (SPD) matrices with eigenvalues in `[m, M]`.
