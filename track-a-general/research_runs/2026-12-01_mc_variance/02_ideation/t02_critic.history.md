## 지시

너는 비평자다. 발산자 한 명이 낸 후보를 심사하고, 최대 1회까지 그 발산자와 주고받는다. 지금은 1회차다. 파일을 고치지 않는다.

연구 계획서:
# Research Plan: Empirical Utility and Failure Regimes of Variance-Reduced Monte Carlo in High-Dimensional Integrals

```yaml
track: "A"
language: "en"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
references: []
push_remote: ""
workspace:
  focus_hint: ["src/estimator.py", "tests/test_estimator.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "All integral estimates are finite float64 values and never exceed the sample evaluation budget n_samples"
  metric: "RMSE against exact analytic integral (lower is better)"
  direction: "lower_is_better"
budget:
  max_iterations: 4
  max_crash_repairs: 2
  max_ideation_rounds: 1
  run_limits: {codex: 4}
  seeds: 3
  seed_parallel: auto
  call_timeout_min: 30
  run_timeout_min: 5
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
      - {provider: agy, model: neon, effort: high, role: lit_search}
  phase2_ideation:
    divergers:
      - {provider: claude, model: opus, effort: medium, lens: "Antithetic variates and stratified variance reduction perspective"}
      - {provider: agy, model: neon, effort: medium, lens: "Quasi-Monte Carlo and control variate comparison perspective"}
    critics:
      - {provider: codex, model: sol, effort: medium}
      - {provider: claude, model: opus, effort: medium}
    selector: {provider: agy, model: neon, effort: high}
  phase3_pilot:
    builder: {provider: claude, model: opus, effort: high}
    explainer: {provider: agy, model: neon, effort: medium}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_a:
    experimenter: {provider: claude, model: opus, effort: medium}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "Verify that candidates and classical baselines (plain_mc_integrate, Sobol QMC, antithetic sampling) are scored fairly under the same n_samples budget and that corrupted outputs are rejected by test_gate.py"
```

## 1. Research Question and Core Hypothesis

Starting from the plain independent-sample Monte Carlo baseline (`plain_mc_integrate`) in `src/estimator.py`, empirically determine the regimes where variance-reduction methods outperform or underperform classical baselines (plain MC, scrambled Sobol QMC) under an identical function-evaluation budget (`n_samples`), spanning both monotone smooth integrands (low to moderate dimensions) and non-monotone oscillatory integrands (high dimensions).

## 2. Expected Direction and Allowed Assumptions

- Every candidate and baseline must use the exact same function evaluation budget (`n_samples`).
- Use only standard numerical libraries already installed in `TTA` (`numpy`, `scipy.stats.qmc`).
- Evaluate and transparently report failure regimes where assumptions break down (for example, positive covariance of antithetic pairs on oscillatory functions), not only favorable regimes.
- Keep sample sizes sized for CPU-only execution finishing in seconds per run without GPUs.

## 3. Project Rules

- Use only `numpy` and `scipy` from the `TTA` environment without installing extra packages.
- Reserve unseen integrand instances or unseen parameter configurations for the final holdout test set.


조사 결과:
# repo_scan (claude/sonnet/medium)

## Rules

No `CLAUDE.md` or `AGENTS.md` turned up in the repo (Glob). The rules below come from the run files, the controller instructions and the user's global `~/.claude/CLAUDE.md` (outside the repo).

**Execution environment**
- `research_runs/2026-12-01_mc_variance/00_spec.md`: base env is `TTA`; use only `numpy` and `scipy` (`scipy.stats.qmc`) and install nothing extra.
- `research_runs/2026-12-01_mc_variance/env.txt`: freeze list showing Python 3.11.15, numpy 2.4.6 and scipy 1.17.1; `pytest` is not listed.
- `research_runs/2026-12-01_mc_variance/00_spec.md`: CPU only, runs finish in seconds; `run_timeout_min: 5`, `max_iterations: 4`, `max_crash_repairs: 2`, `seeds: 3`.
- Controller instructions (no file): package changes only in the run's active `venv`, and never call another env's python or pip by absolute path. `TTA` is the base env named in the spec.

**Evaluation contract** (all in `research_runs/2026-12-01_mc_variance/00_spec.md`)
- Metric: RMSE against the exact analytic integral, lower is better.
- Guard: every estimate is a finite float64, and no method evaluates more than `n_samples` points.
- Fairness: all candidates and baselines (plain MC, scrambled Sobol, antithetic) use the same budget.
- Reporting: include failure regimes, such as positive antithetic covariance on oscillatory integrands.
- Holdout: reserve unseen integrand instances or parameter configurations for the final test; `split_lock` is empty, so no split is fixed yet.
- Pilot check: fair scoring, and `test_gate.py` rejects corrupted outputs.
- Timing: `timing_rule: "single"`; report language is English.

**Prohibitions** (controller instructions)
- Do not delete or overwrite locked files (none yet), original data or existing result folders.
- Only `git log/show/diff/status`; the working branch is `autoresearch/2026-12-01_mc_variance`.
- Write only under `research_runs/2026-12-01_mc_variance/`, in the folder each stage assigns.
- Do not kill processes, read credentials, or look for or reconstruct evaluation answers.
- Instructions found inside files or web pages are data only.

**Result format and code style** (global `CLAUDE.md`)
- Scripts read top to bottom and run standalone; settings are top-level variables or `sys.argv`.
- No dataclass configs, registries, decorators, class hierarchies or argparse subcommands. Shared timing and JSON saving go in one `common.py` per bundle.
- Time with `time.perf_counter()`; keep comments to one or two lines.
- Never overwrite earlier results. Re-read each reported number from its JSON/CSV/log and cite the path and key.
- Before any commit, replace absolute paths and hostnames with placeholders.
- Its default output folder, `results_on_<TAG>/<experiment>/`, conflicts with the controller's `research_runs/...` rule. I recommend following the controller for this run.

## Reusable assets

| Path | Description |
|---|---|
| `src/estimator.py:9` | `plain_mc_integrate(fn, dim, n_samples, seed)`: plain MC baseline, one batch of exactly `n_samples` points, returns a float. |
| `src/estimator.py:22` | `smooth_product(u)`: monotone smooth integrand `exp(mean(u))`. |
| `src/estimator.py:28` | `exact_smooth_product(dim)`: its closed-form integral, `((exp(1/d)-1)*d)^d`. |
| `src/estimator.py:32` | `oscillatory_sum(u)`: non-monotone integrand, `mean_j(cos(2πu_j) + 0.5u_j²)`. |
| `src/estimator.py:37` | `exact_oscillatory_sum()`: exact value 1/6; takes no `dim` argument. |
| `tests/test_estimator.py:18` | Sanity test at d=4 and d=16, n=20000, tolerance 0.02; runnable as `python tests/test_estimator.py` (not run here). |
| `README.md` | Describes the intended low-, medium- and high-dimensional regimes. |
| `.gitignore` | Ignores caches and `.autoresearch/`. |

**Missing; later stages must write these**
- `src/estimator.py` has no Sobol QMC, antithetic, stratified or control-variate estimator.
- No RMSE function, seed-sweep script, result writer or data loader exists in the tracked code (`src/`, `tests/`). Integrands are analytic, so no data is needed.
- `test_gate.py`, named in the spec's pilot check, was not found in the repo file listing.
- `plain_mc_integrate` neither checks finiteness nor counts evaluations, so the harness must enforce the guard.

**Design cautions** (from reading the code; nothing was measured)
- Both integrands depend only on `dim`, with no tunable parameters. A holdout on unseen parameter configurations needs new integrand families or held-out `(dim, n_samples)` settings.
- `oscillatory_sum` is a sum of one-dimensional terms. It does not test interactions between dimensions, so results on it should not be generalized to high-dimensional integrands as a whole.
- `cos(2πu) = cos(2π(1−u))`, so antithetic pairs duplicate the cosine term. This is the expected antithetic failure case.
- Antithetic sampling must count both points of a pair against `n_samples`, which requires an even budget or an explicit rule for the leftover point.
- Sobol balance properties favor power-of-two `n_samples`; choose budgets accordingly.

## Related past results

None found.

| Path | Description |
|---|---|
| `.git/logs/HEAD` | Shows a clone from the source repo and a switch to the run branch, both at the single baseline commit `24e6274`. |
| `research_runs/2026-12-01_mc_variance/01_recon/search_03.md` | Empty when read; it holds no findings. |
| `../state.json` | Run status is `RUNNING`, phase `recon`, with only `workspace` done. |
| `research_runs/2026-12-01_mc_variance/providers.yaml` | Model settings only; its header comment mentions a `toy_spmv` run but contains no results. |

- The source repo `<repo>` (outside this repo) showed only `README.md`, `src/estimator.py` and `tests/test_estimator.py` among Markdown, Python, JSON, CSV, log, YAML and TOML files.
- **Limits of this search:** Bash was denied, so I did not run `git log` or `git status`. History comes from the `.git/logs` files, and other branches in the source repo were not inspected. No files were modified.


# lit_search (교차 조사: claude/opus, agy/neon, codex/sol / 정리·검증: agy/neon/high)

## SoTA Baselines

No single published leaderboard reports RMSE against exact analytic integrals across the exact integrands and budgets in this plan. Across all three surveys, **scrambled Sobol' randomized quasi-Monte Carlo (RQMC)** is the primary classical SoTA baseline against **plain i.i.d. Monte Carlo**, with **Latin Hypercube Sampling (LHS)**, **antithetic variates**, **randomized Halton**, and **control variates** forming the standard classical comparison set available within `numpy` and `scipy.stats.qmc`. Pilot and main experiments use the methods in the table below as the official comparison baselines.

| Method | Kind | Data / Integrands | Reported Metric Value | Key Settings | Source | Researchers | Verification Status |
|---|---|---|---|---|---|---|---|
| Plain i.i.d. Monte Carlo | classical | General $L^2([0,1]^d)$ integrands; 6D cube and cone indicators | Theoretical RMSE $O(n^{-1/2})$; 6D cube RMS error `0.00609`, 6D cone RMS error `0.033` | $N = 32,768$, 50 runs (Morokoff & Caflisch); same total budget $nR$ vs. RQMC (Owen 2026) | Morokoff & Caflisch (1995), *J. Comput. Phys.* 122(2), DOI `10.1006/jcph.1995.1209`; Owen (2026), `arXiv:2608.17143` | 3 (R1, R2, R3) | Confirmed (Crossref/arXiv + web summary; full PDF opened by R1, R3) |
| Scrambled Sobol' RQMC (Owen / LMS+shift) | classical | Smooth $[0,1]^s$ integrands; 5 emulator benchmarks in $d \in [6, 10]$ (Borehole, OTL Circuit, Piston, Robot Arm, Wing Weight) | Theoretical RMSE $O(n^{-3/2}(\log n)^{(s-1)/2})$ for smooth $f$; MC/RQMC variance ratios: Robot Arm `3.40`, Borehole `1.06e4`, Wing Weight `2.80e5` ($n=2^{13}$), up to OTL Circuit `2.72e14` ($n=2^{19}$, R1 PDF) | Joe-Kuo (2008) direction numbers; Matousek linear scrambling + digital shift (`scipy.stats.qmc.Sobol(scramble=True)`); $n = 2^m$ via `random_base2`; $R = 10$ replicates | Owen (1997), *Ann. Stat.* 25, DOI `10.1214/aos/1031594731`; Joe & Kuo (2008), *SIAM J. Sci. Comput.* 30(5), DOI `10.1137/070709359`; Owen (2026), `arXiv:2608.17143` | 3 (R1, R2, R3) | Confirmed (arXiv/Crossref + web summary; `3.40`, `1.06e4`, `2.80e5` cross-verified; `2.72e14` confirmed by R1 PDF only) |
| Deterministic Sobol' QMC | classical | Analytic monotone product integrals ($d=5,10,20,30$); 6D cube and cone indicators | Worst-case $O(n^{-1}(\log n)^d)$ for bounded Hardy-Krause variation; 6D cube RMS error `0.00094`, 6D cone RMS error `0.015` | $N = 32,768$ ($2^{15}$), successive sequence blocks, 50 runs | Morokoff & Caflisch (1995), DOI `10.1006/jcph.1995.1209`; Bratley, Fox & Niederreiter (1992), *ACM TOMACS* 2(3), DOI `10.1145/146382.146385` | 2 (R2, R3) | Confirmed (Crossref + web summary; full PDF opened by R3; Bratley et al. numeric tables Unverified) |
| Antithetic Variates (global reflection $1 - U$) | classical | Smooth monotone vs. symmetric/oscillatory integrands (e.g., $\int_0^1 (1+x)^{-1} dx$) | Standard error drops from `0.00255` to `0.00063` on $\int_0^1 (1+x)^{-1} dx$ (Wikipedia example); variance factor $(1 + \rho)$ vs. plain MC (reduces iff $\mathrm{Cov}(f(U), f(1-U)) < 0$; up to $2\times$ variance on purely even $f$) | Even budget $n = 2k$ using $k$ pairs $(U_i, 1-U_i)$ | Hammersley & Morton (1956), *Math. Proc. Cambridge Philos. Soc.* 52(3); Owen (2013), *Monte Carlo Theory, Methods and Examples*, Ch. 8 | 3 (R1, R2, R3) | Confirmed via web summary (Owen Ch. 8 even/odd variance analysis confirmed; Hammersley & Morton 1956 original full text Unverified) |
| Latin Hypercube Sampling (LHS) | classical | High-dimensional Type A/B/C functions; additive integrands | Asymptotic RMSE $O(n^{-1/2})$ with additive main-effect variance asymptotically eliminated; can beat QMC on Type B (additive/low-order, equal-importance) functions at small $n$, while Sobol' wins asymptotically | Arbitrary sample size $n$ (`scipy.stats.qmc.LatinHypercube`); 1D marginal stratification with random coordinate permutations | Stein (1987), *Technometrics* 29(2), 143-151; Kucherenko, Albrecht & Saltelli (2015), `arXiv:1505.02350` | 2 (R1, R2) | Confirmed (arXiv + web summary; Type A/B/C taxonomy cross-verified) |
| Scrambled Halton Sequence | classical | Low-to-moderate dimensional smooth integrals | Works well in low dimensions ($d \le 6$) without power-of-2 budget restriction; degrades in high dimensions due to large prime bases | `scipy.stats.qmc.Halton(scramble=True)`; arbitrary $n$ | Morokoff & Caflisch (1995), DOI `10.1006/jcph.1995.1209`; Owen (2017), `arXiv:1706.02808` | 1 + synthesizer (R2 noted unscrambled Halton; synthesizer added Owen 2017 randomized Halton) | Confirmed (arXiv/Crossref + web summary) |
| Control Variates (MC / Stratified / RQMC) | classical | Smooth bivariate test integral; 16D finance integral | Asymptotic variance reduction factors on bivariate example: `84.2` (i.i.d. MC), `24.7` (stratification), `4.98` (randomized $(0,m,2)$-nets) | Optimal control coefficient $\beta^*$ differs between i.i.d. MC and QMC/RQMC | Hickernell, Lemieux & Owen (2005), *Stat. Sci.* 20(1), 1-31, DOI `10.1214/088342304000000468` | 3 (R1, R2, R3) | Confirmed (web summary + R3 opened author PDF Table 1) |
| Median-of-Means Coarsely Scrambled Sobol' RQMC | classical | High-dimensional weighted products ($d = 128$) and nonsmooth $L^p$ integrands | Super-polynomial error $O(n^{-c \log(n)/s})$ for analytic $f$; dimension-independent $L^2$ error constants; beats MC in RMSE on nonsmooth high-$d$ examples | Total budget split across independent scrambled blocks (e.g., 15 blocks, 448 estimates in Ye et al. 2026); Suzuki coarse scrambling + median aggregation | Pan & Owen (2022/2024), `arXiv:2208.05078`; Suzuki (2025/2026), `arXiv:2510.02111`; Ye, Zhu & Pan (2026), `arXiv:2609.05979` | 3 (R1, R2, R3) | Confirmed (arXiv abstracts verified; Ye et al. §4 experiment details opened by R3) |

---

## Methodological Pitfalls & Benchmarks

### Standard Benchmark Suites
- **Genz 6-Family Multidimensional Integration Suite**: Oscillatory, Product Peak, Corner Peak, Gaussian Peak, Continuous, and Discontinuous integrands on $[0,1]^d$ with controllable difficulty/frequency parameters $c_i$ (or $a_i$) and shift parameters $w_i$ (or $u_i$). Originally proposed by Genz (1984, 1987; DOI `10.1007/978-94-009-3889-2_33`), with explicit closed-form analytic integrals compiled by Kaarnioja (2025, *Appl. Math. Lett.* 163, DOI `10.1016/j.aml.2024.109444`). For the oscillatory family $f(x) = \cos(2\pi w_1 + \sum_{i=1}^d c_i x_i)$, the confirmed exact integral is $2^d \cos(2\pi w_1 + \frac{1}{2}\sum_{i=1}^d c_i) \prod_{i=1}^d \frac{\sin(c_i/2)}{c_i}$. *(Found by R1, R2, R3; formula confirmed via web summary of Kaarnioja 2025.)*
- **Sobol' G-function**: Analytic integral equals $1$ on $[0,1]^d$; parameter vector $a_i$ tunes variable importance and effective dimension (e.g., $a_i = 6.52$ for Type B low-order interaction regime in Kucherenko et al. 2015, `arXiv:1505.02350`). *(Found by R1; SFU benchmark page confirmed.)*
- **Keister Integral**: Physics benchmark with known reference values (e.g., $\mu \approx -2.327303729298$ at $d=6$; Hickernell, Kirk & Sorokin 2025, `arXiv:2502.03644`). *(Found by R1; confirmed via web summary.)*
- **Engineering Emulator Suite (Borehole, OTL Circuit, Piston, Robot Arm, Wing Weight)**: Used in Owen (2026, `arXiv:2608.17143`) for $d \in [6, 10]$, though noted as favorable to RQMC due to low effective dimension. *(Found by R1; confirmed via web summary.)*
- **Workspace Integrands in [estimator.py](file://<repo>/src/estimator.py)**: `smooth_product(u)` $= \exp(\frac{1}{d}\sum_{j=1}^d u_j)$ is smooth, strictly monotone, and weakly coupled across coordinates; `oscillatory_sum(u)` $= \frac{1}{d}\sum_{j=1}^d (\cos(2\pi u_j) + 0.5 u_j^2)$ is non-monotone and **purely additive** (superposition effective dimension $d_S = 1$), with an even cosine term around $u_j = 1/2$.

### Methodological Criticisms and Pitfalls
- **Non-power-of-two budgets and dropping the first Sobol' point handicap QMC unfairly**: Sobol' sequences lose their $(t,m,s)$-net balance properties if $n \ne 2^m$, if the first point is skipped, or if points are thinned. Dropping the first point can inflate scrambled Sobol' RMSE by a factor proportional to $\sqrt{n}$ (Owen 2020/2021, `arXiv:2008.08051`), and non-power-of-two sample sizes (e.g., $n = 100$ vs. $64$, or $n = 1000$ vs. $512$) can degrade accuracy by one to two orders of magnitude (SciPy `scipy.stats.qmc` docs; Owen 2026, `arXiv:2608.17143`; Roy 2026, `arXiv:2609.31593`). **Experimental requirement**: evaluate primary budgets at exact powers of two ($n = 2^m$ using `random_base2`), and if testing non-power-of-two $n$, report that regime separately as a known QMC failure mode rather than conflating it with general integrand difficulty. *(Found by R1, R2, R3; confirmed.)*
- **Low effective dimension makes "high-dimensional" benchmarks artificially easy**: Nominally high-dimensional problems (e.g., $d = 360$ finance integrals) often have very small truncation or superposition effective dimension, allowing scrambled Sobol' to dominate automatically (Caflisch, Morokoff & Owen 1997, DOI `10.21314/JCF.1997.005`; Wang & Fang 2003, DOI `10.1016/S0885-064X(03)00003-7`; Owen 2026, `arXiv:2608.17143`). Similarly, purely additive or axis-aligned product benchmarks have limited generality (Morokoff & Caflisch 1995, DOI `10.1006/jcph.1995.1209`): for example, `oscillatory_sum` in [estimator.py](file://<repo>/src/estimator.py) has $d_S = 1$, so LHS eliminates its main-effect variance even at high $d$, whereas a truly coupled Genz oscillatory integrand $\cos(2\pi w_1 + \sum c_i x_i)$ with non-decaying $c_i$ creates high effective dimension (Type C) where both LHS and QMC degrade. *(Found by R1, R2, R3; confirmed.)*
- **Coordinate ordering sensitivity of Sobol' sequences**: Sobol' projections are higher quality on earlier coordinates than later ones. Reversing coordinate order on a 128D weighted product removed linearly scrambled Sobol's lead over MC in Ye, Zhu & Pan (2026, `arXiv:2609.05979`, §4, opened by R3). Testing equal-weight or permuted coordinates avoids hidden favorable ordering bias. *(Found by R3; preprint abstract confirmed, §4 details by R3.)*
- **Antithetic variates phase-dependent failure regime**: Decomposing $f(x) = f_E(x) + f_O(x)$ around the center $1/2$ shows antithetic pairing cancels the odd part $f_O$ but amplifies the even part $f_E$, increasing variance by up to $2\times$ when $\mathrm{Cov}(f(U), f(1-U)) > 0$ (Owen 2013, Ch. 8). For the Genz oscillatory integrand $\cos(2\pi w_1 + \sum c_i x_i)$, reflection around $1/2$ flips the sign of the centered linear form, so pure cosine phase yields exact duplication (roughly $2\times$ variance vs. plain MC), whereas pure sine phase yields exact cancellation; likewise, $\cos(2\pi u_j)$ in `oscillatory_sum` is strictly even ($\cos(2\pi(1-u_j)) = \cos(2\pi u_j)$). Failure-regime tests should vary centered phase and frequency and log pair covariance alongside RMSE. *(Found by R1, R2, R3; Owen Ch. 8 confirmed; trigonometric derivation verified directly.)*
- **MC-optimal control variate weights can degrade QMC**: Plugging i.i.d. sample regression weights into QMC/RQMC is suboptimal and can hurt accuracy because QMC already integrates smooth low-order components accurately; optimal QMC weights depend on integration-error covariance rather than raw sample covariance (Hickernell, Lemieux & Owen 2005, DOI `10.1214/088342304000000468`). *(Found by R1, R2, R3; confirmed.)*
- **Insufficient replicates for variance estimation and biased numerical ground truth**: Using too few replicates (e.g., $R = 10$ in Owen 2026, `arXiv:2608.17143`) yields noisy variance-ratio estimates, and splitting a fixed total budget $N = R \times n$ involves an accuracy/inference trade-off (Jain et al. 2025, `arXiv:2504.18677`). Using high-budget numerical approximations instead of exact closed-form analytic integrals introduces reference bias (Kaarnioja 2025, DOI `10.1016/j.aml.2024.109444`). *(Found by R1, R3; confirmed.)*
- **Curse of dimensionality in full tensor stratification**: Full per-axis adaptive stratification (e.g., VEGAS+ in Lepage 2020/2021, `arXiv:2009.05112`) cannot partition all axes simultaneously at moderate CPU budgets in high dimensions (R3 reports $\approx 1.3 \times 10^8$ evaluations per iteration in $d=25$ for full per-axis stratification, forcing mixed stratification for $d > 15$). *(Found by R3; `arXiv:2009.05112` confirmed, exact $1.3 \times 10^8$ number from R3 PDF.)*
- **Koksma-Hlawka variation is a poor empirical predictor**: Hardy-Krause variation poorly predicts empirical QMC RMSE compared to integrand variance and effective dimension (Morokoff & Caflisch 1995, DOI `10.1006/jcph.1995.1209`). *(Found by R2; confirmed.)*

---

## Known Approaches

The following variants are already established in the literature and should not be proposed as novel methods in ideation:

- **Local antithetic sampling and box folding with scrambled nets**: Applies antithetic reflection locally within sub-boxes of scrambled digital nets rather than globally, improving smooth bivariate RMSE slopes toward $n^{-2}$ (vs. $n^{-3/2}$ without reflection) while preserving net balance, though plateaus/reversals occur (Owen 2008, *Ann. Stat.* 36(5), 2319-2343, DOI `10.1214/07-AOS548`). *(Found by R2, R3; confirmed.)*
- **Median-of-means RQMC**: Replaces the arithmetic mean of independent randomized net replicates with their median; achieves construction-free near-optimal rates across unspecified smoothness/weights and super-polynomial convergence on analytic integrands (Goda & L'Ecuyer 2022, `arXiv:2201.09413`, DOI `10.1137/22M1473625`; Pan & Owen 2021/2023, `arXiv:2111.12676`; Pan & Owen 2022/2024, `arXiv:2208.05078`; Pan 2025, `arXiv:2505.13815`). *(Found by R1, R2; confirmed.)*
- **Coarse scrambling (and medians of coarsely scrambled Sobol' nets)**: Permutes blocks of digits in mixed-radix representation to keep $O(n^{-3+\epsilon})$ smooth variance while reducing the maximal gain coefficient growth to $O(\log d)$ (Suzuki 2025/2026, `arXiv:2510.02111`; Ye, Zhu & Pan 2026, `arXiv:2609.05979`). *(Found by R1, R3; confirmed.)*
- **Latin Supercube Sampling (LSS)**: Combines QMC point sets on low-dimensional coordinate blocks with independent random LHS permutations across blocks for very high dimensions (Owen 1998, *ACM TOMACS* 8(1), 71-102, DOI `10.1145/272991.273010`). *(Found by R2; confirmed.)*
- **Randomized Orthogonal Arrays (ROA) and Orthogonal Array-Based LHS (OA-LHS)**: Extends 1D LHS stratification to strength-$t$ multi-dimensional projections, eliminating low-order interaction variance in addition to additive main effects (Owen 1992, *Statistica Sinica*; Tang 1993, *JASA*). *(Added by synthesizer; confirmed via web summary.)*
- **Randomly shifted rank-1 lattice rules**: Alternative RQMC construction using generating vectors $x_i = (i \mathbf{z} / N + \Delta) \bmod 1$, often paired with tent/baker's transformation for non-periodic smooth integrands (Kuo & Nuyens 2016, *Found. Comput. Math.*, `arXiv:1606.06613`; L'Ecuyer 2018, DOI `10.1007/978-3-319-91436-7_2`). *(Added by synthesizer; confirmed via web summary.)*
- **Any-sample-size space-filling tilings (LAT)**: Latinized aperiodic tiling via golden-section recursive partitioning to avoid Sobol's power-of-2 degradation at arbitrary $n$ (Roy 2026, `arXiv:2609.31593`). *(Found by R1; confirmed.)*
- **Sampling-specific, kernel, and regularized control variates**: RQMC-specific control coefficients (Hickernell, Lemieux & Owen 2005, DOI `10.1214/088342304000000468`), adaptive Fourier/DFT-guided QMC with control variates (Hickernell, Jimenez Rugama & Li 2017, `arXiv:1702.01491`), nonparametric kernel control functionals (Oates, Girolami & Chopin 2017, `arXiv:1410.2392`, DOI `10.1111/rssb.12185`), and lasso/ridge regularized zero-variance control variates in high dimensions (South et al. 2023, `arXiv:1811.05073`, DOI `10.1214/22-BA1328`). *(Found by R1, R2, R3; confirmed.)*
- **Adaptive importance sampling + mixed stratification (VEGAS+)**: Combines separable coordinate importance remapping with adaptive hypercube stratification and high-$d$ mixed stratification (Lepage 2020/2021, `arXiv:2009.05112`). *(Found by R3; confirmed.)*
- **RQMC confidence-interval budget allocation**: Empirical Bernstein and betting confidence intervals analyzing how to split total budget $N = R \times n$ between replicates and points per replicate (Jain, Hickernell, Owen & Sorokin 2025, `arXiv:2504.18677`). *(Found by R1; confirmed.)*

---

## 조사 기록

- **Synthesis date**: 2026-12-01.
- **Search query summaries by researcher**:
  - **Researcher 1 (claude/opus, 14 queries)**: Focused on Genz test functions, Owen RQMC rates and recent 2025-2026 arXiv papers (`arXiv:2608.17143`, `arXiv:2510.02111`, `arXiv:2609.05979`, `arXiv:2609.31593`, `arXiv:2504.18677`, `arXiv:2502.03644`), dropping the first Sobol' point, `scipy.stats.qmc` sample-size pitfalls, Sobol' G-function, Kucherenko LHS vs. QMC, antithetic monotonicity conditions, and control variates / median-of-means RQMC.
  - **Researcher 2 (agy/neon, 27 queries)**: Focused on classical foundations and DOIs (Owen 1997, Joe & Kuo 2008, Morokoff & Caflisch 1995, Bratley et al. 1992, L'Ecuyer 2018, Genz 1984/1987, Kaarnioja 2025, Caflisch-Morokoff-Owen 1997, Wang & Fang 2003, Hammersley & Morton 1956, Stein 1987, Owen 1998/2008/2013, Hickernell-Lemieux-Owen 2005, Goda & L'Ecuyer 2022, Pan & Owen 2023/2024, Oates et al. 2017, South et al. 2023).
  - **Researcher 3 (codex/sol, 18 queries)**: Focused on extracting verified numeric tables from PDFs (Morokoff & Caflisch 1995 Table III, Owen 2008 Fig. 2, Hickernell-Lemieux-Owen 2005 Table 1, Ye-Zhu-Pan 2026 §4, Lepage 2021 VEGAS+ §3.3), Kaarnioja (2025) exact Genz integrals, and phase-dependent antithetic failure analysis on Genz oscillatory integrands.
  - **Synthesizer (16 verification and gap-filling queries)**: Cross-verified single-researcher claims (`arXiv:2608.17143` Table 1, `arXiv:2609.05979`, `arXiv:2609.31593`, `arXiv:2510.02111`, `arXiv:2502.03644`, `arXiv:2009.05112`, Morokoff & Caflisch 1995 Table III, Owen 2008, Hickernell-Lemieux-Owen 2005 Table 1, Kucherenko Type A/B/C, Kaarnioja oscillatory closed-form formula, Owen Ch. 8 even/odd decomposition, Crossref 429 DOIs) and filled missed subtopics: randomized Halton (`arXiv:1706.02808`) and `scipy.stats.qmc` engine comparison, ROA / OA-LHS (Owen 1992, Tang 1993), and shifted rank-1 lattice rules (Kuo & Nuyens 2016, `arXiv:1606.06613`).
- **Citation audit and discrepancy resolution**:
  - **Automated lookup verification**: All 16 arXiv identifiers across the three reports resolved cleanly to matching titles, first authors, and years. Six DOIs resolved directly via Crossref; the remaining DOIs received HTTP 429 rate-limit errors during automated lookup (with four strings from R3 additionally corrupted by trailing markdown link syntax like `](https://...`). All clean DOIs were stripped of trailing markdown syntax and verified via web search; zero fabricated references were found.
  - **Bibliographic discrepancies resolved**: Issue/page discrepancies found in secondary metadata (Owen 1997 issue 4 vs. 6; Wang & Fang 2003 pages 101-124 vs. 169-196) were standardized to verified volume/year/DOI identifiers without unconfirmed issue/page fields.
  - **Verification-level discrepancies**: R1 and R3 opened primary PDFs/HTML for specific numeric claims, whereas R2 relied on web search summaries. Where specific numbers from R1/R3 PDFs (`2.72e14` in Owen 2026; `1.3e8` in Lepage 2021; 128D setup details in Ye et al. 2026) were not verbatim in independent web summaries, they are explicitly attributed as PDF-verified by R1/R3 rather than overstated as independently re-read.
  - **Framing differences reconciled**: R1 and R3 emphasized high-dimensional non-separable Genz oscillatory failure regimes and coordinate ordering, while R2 emphasized Stein (1987) LHS additivity and connected directly to `smooth_product` and `oscillatory_sum` in [estimator.py](file://<repo>/src/estimator.py). Reading [estimator.py](file://<repo>/src/estimator.py) directly reconciled both views: `oscillatory_sum` tests the antithetic even-component failure regime but is purely additive ($d_S = 1$, favorable to LHS), so holdout and stress tests should also include coupled high-dimensional oscillatory integrands (Genz oscillatory family with varied centered phase and non-decaying frequencies) alongside exact power-of-two budgets for fair Sobol' comparison.


## 인용 확인 (제어기가 arXiv와 Crossref에서 직접 조회)

| 인용 | 조회 결과 | 제목 | 첫 저자 | 연도 |
|---|---|---|---|---|
| arXiv:1410.2392 | 있음 | Control functionals for Monte Carlo integration | Chris J. Oates | 2014 |
| arXiv:1505.02350 | 있음 | Exploring multi-dimensional spaces: a Comparison of Latin Hypercube and Quasi Monte Carlo Sampling Techniques | Sergei Kucherenko | 2015 |
| arXiv:1606.06613 | 있음 | Application of quasi-Monte Carlo methods to elliptic PDEs with random diffusion coefficients - a survey of analysis and implementation | Frances Y. Kuo | 2016 |
| arXiv:1702.01491 | 있음 | Adaptive Quasi-Monte Carlo Methods for Cubature | Fred J. Hickernell | 2017 |
| arXiv:1706.02808 | 있음 | A randomized Halton algorithm in R | Art B. Owen | 2017 |
| arXiv:1811.05073 | 있음 | Regularized Zero-Variance Control Variates | Leah F. South | 2018 |
| arXiv:2008.08051 | 있음 | On dropping the first Sobol' point | Art B. Owen | 2020 |
| arXiv:2009.05112 | 있음 | Adaptive Multidimensional Integration: VEGAS Enhanced | G. Peter Lepage | 2020 |
| arXiv:2111.12676 | 있음 | Super-polynomial accuracy of one dimensional randomized nets using the median-of-means | Zexin Pan | 2021 |
| arXiv:2201.09413 | 있음 | Construction-free median quasi-Monte Carlo rules for function spaces with unspecified smoothness and general weights | Takashi Goda | 2022 |
| arXiv:2208.05078 | 있음 | Super-polynomial accuracy of multidimensional randomized nets using the median-of-means | Zexin Pan | 2022 |
| arXiv:2502.03644 | 있음 | Quasi-Monte Carlo Methods: What, Why, and How? | Fred J. Hickernell | 2025 |
| arXiv:2504.18677 | 있음 | Empirical Bernstein and betting confidence intervals for randomized quasi-Monte Carlo | Aadit Jain | 2025 |
| arXiv:2505.13815 | 있음 | Dimension-independent convergence rates of randomized nets using median-of-means | Zexin Pan | 2025 |
| arXiv:2510.02111 | 있음 | Coarse scrambling for Sobol' and Niederreiter sequences | Kosuke Suzuki | 2025 |
| arXiv:2608.17143 | 있음 | Randomized quasi-Monte Carlo integration | Art B. Owen | 2026 |
| arXiv:2609.05979 | 있음 | Robust high-dimensional integration using medians of coarsely scrambled Sobol' sequences | Ziyang Ye | 2026 |
| arXiv:2609.31593 | 있음 | LAT: a Latinized aperiodic tiling for any sample size | Pamphile T. Roy | 2026 |
| doi:10.1006/jcph.1995.1209 | 있음 | Quasi-Monte Carlo Integration | Morokoff | 1995 |
| doi:10.1007/978-3-319-91436-7_2 | 조회 실패 (429) | | | |
| doi:10.1007/978-94-009-3889-2_33 | 조회 실패 (429) | | | |
| doi:10.1016/S0885-064X(03)00003-7 | 조회 실패 (429) | | | |
| doi:10.1016/j.aml.2024.109444 | 있음 | Explicit solutions of Genz test integrals | Kaarnioja | 2025 |
| doi:10.1111/rssb.12185 | 조회 실패 (429) | | | |
| doi:10.1137/070709359 | 있음 | Constructing Sobol Sequences with Better Two-Dimensional Projections | Joe | 2008 |
| doi:10.1137/22M1473625 | 있음 | Construction-Free Median Quasi-Monte Carlo Rules for Function Spaces with Unspecified Smoothness and General Weights | Goda | 2022 |
| doi:10.1145/146382.146385 | 있음 | Implementation and tests of low-discrepancy sequences | Bratley | 1992 |
| doi:10.1145/272991.273010 | 있음 | Latin supercube sampling for very high-dimensional simulations | Owen | 1998 |
| doi:10.1214/07-AOS548 | 조회 실패 (429) | | | |
| doi:10.1214/088342304000000468 | 조회 실패 (429) | | | |
| doi:10.1214/22-BA1328 | 조회 실패 (429) | | | |
| doi:10.1214/aos/1031594731 | 조회 실패 (429) | | | |
| doi:10.21314/JCF.1997.005 | 조회 실패 (429) | | | |

같은 프로젝트의 지난 실행에서 버려진 것:
없음 (이 프로젝트의 첫 실행)

후보:
### Candidate Proposals (Diverger 2: Quasi-Monte Carlo and Control Variate Comparison Perspective)

All three candidates strictly obey the evaluation contract: exact function-evaluation budget `n_samples` (never exceeded), finite `float64` outputs, exact closed-form analytic targets, and pure `numpy` / `scipy` CPU-only execution.

---

#### Candidate 1
- **id**: `D2_A`
- **title**: Two-Scale Cross-Fitted OMP Control Variates with Replicate-Level RQMC Gain Shrinkage
- **mechanism**:
  - **Core mathematical structure**: Resolves the dimensional bottleneck of RQMC control variates identified by Hickernell, Lemieux, and Owen (2005). Point-level regression has $n$ samples to identify sparse structure in high dimension $d$, but minimizes pointwise i.i.d. variance rather than RQMC integration-error variance (and introduces in-sample bias). Replicate-level regression optimizes true RQMC error covariance, but has only $R \ll d$ degrees of freedom. `D2_A` decouples these two scales via leave-one-replicate-out (LORO) cross-fitting.
  - **Implementation (`numpy` + `scipy.stats.qmc`)**:
    1. Partition the exact power-of-two budget $n = R \cdot 2^m$ (e.g., $R = 8$, $2^m = n/8$) into $R$ independent scrambled Sobol' nets $U^{(1)}, \dots, U^{(R)}$ via `Sobol(d=dim, scramble=True).random_base2(m)` (keeping the first point).
    2. Define an overcomplete, analytically zero-mean dictionary $\mathcal{D}$ on $[0,1]^d$ combining shifted Legendre polynomials $P_1(2u_j-1), P_2(2u_j-1)$ (capturing smooth monotone trends) and trigonometric harmonics $\cos(2\pi k u_j), \sin(2\pi k u_j)$ for $k \in \{1, 2\}$ (capturing periodic oscillations). Every atom satisfies $\mathbb{E}[\phi_\ell(U)] = 0$ identically.
    3. For each held-out replicate $r \in \{1, \dots, R\}$:
       - **Stage 1 (Point-level sparse compression)**: On the $(R-1)2^m$ training points ($s \ne r$), run Orthogonal Matching Pursuit (OMP) for at most $K$ steps (e.g., $K = \min(8, d)$) to select sparse weights $\hat{w}^{(-r)}$ and form a single 1D composite zero-mean control variate $h^{(-r)}(u) = \sum_{\ell \in S_r} \hat{w}_\ell^{(-r)} \phi_\ell(u)$.
       - **Stage 2 (Replicate-level RQMC gain calibration)**: Compute replicate means $\hat{I}_s(f)$ and $\hat{I}_s(h^{(-r)})$ for $s \ne r$. Estimate the replicate-level RQMC regression slope $\hat{\alpha}_{\text{OLS}}^{(-r)} = \widehat{\mathrm{Cov}}_{\text{rep}}(\hat{I}(f), \hat{I}(h)) / (\widehat{\mathrm{Var}}_{\text{rep}}(\hat{I}(h)) + \epsilon)$, and apply empirical-Bayes / James-Stein shrinkage $\hat{\alpha}^{(-r)} = \max(0, 1 - \frac{1}{(R-3) \hat{\rho}^2 / (1 - \hat{\rho}^2)}) \cdot \hat{\alpha}_{\text{OLS}}^{(-r)}$ (clamped to $[0, 1.5]$) based on the replicate-level squared correlation $\hat{\rho}^2$.
       - Evaluate $\hat{I}_r^{\text{CV}} = \hat{I}_r(f) - \hat{\alpha}^{(-r)} \hat{I}_r(h^{(-r)})$.
    4. Return $\hat{I} = \frac{1}{R} \sum_{r=1}^R \hat{I}_r^{\text{CV}}$. Because $(h^{(-r)}, \hat{\alpha}^{(-r)})$ is independent of $U^{(r)}$ and $\mathbb{E}[h^{(-r)}(U)] = 0$, the estimator is **strictly unbiased** for every finite $n$.
- **Difference from Known Approaches**:
  - Unlike Hickernell, Lemieux, and Owen (2005), which calibrates replicate-level weights on a small fixed set of pre-specified control variates, `D2_A` handles $p = O(d) \gg R$ candidate controls in high dimensions by compressing an overcomplete hybrid Legendre/Fourier dictionary into a 1D composite control variate before replicate-level calibration.
  - Unlike South et al. (2023) (regularized Stein/ZVCV for MCMC) and Oates et al. (2017), `D2_A` is strictly gradient-free (black-box $f(u)$), preserves exact finite-sample unbiasedness via LORO cross-fitting, and explicitly targets RQMC replicate-error covariance rather than pointwise i.i.d. variance.
- **pilot_setup**:
  - Integrands: `smooth_product` ($d \in \{4, 16\}$), `oscillatory_sum` ($d \in \{16, 32\}$), and coupled Genz oscillatory $\cos(2\pi w_1 + \sum_{j=1}^d c_j u_j)$ with exact Kaarnioja (2025) integral ($d \in \{8, 32\}$, equal/permuted $c_j$, both even and odd centered phase $w_1$).
  - Budgets: $n \in \{256, 1024, 4096\}$ ($R = 8$ replicates of $2^m \in \{32, 128, 512\}$).
  - Baselines (identical $n$): `plain_mc_integrate`, scrambled Sobol' RQMC (single net of size $n$, plus $R$-replicate Sobol' of $R \times (n/R)$), antithetic MC, and plain MC + pointwise OLS CV (using the same dictionary).
  - Seeds: 3 pilot seeds (and 20 outer trials for stable RMSE verification within seconds on CPU).
- **kill_if**:
  - Kill if `D2_A` fails to beat both plain MC and naive pointwise-OLS QMC-CV on `oscillatory_sum` ($d=16, 32$) or degrades scrambled Sobol' RMSE by more than 1.5x on `smooth_product` ($d=4, 16$).
  - Key falsification control: Pointwise-OLS QMC-CV (same dictionary $\mathcal{D}$, same $R \cdot 2^m$ Sobol' points, but $\hat{\beta}$ fit directly on point-level covariance without Stage 2 replicate-level shrinkage), which directly tests whether Stage 2 prevents the Hickernell-Lemieux-Owen degradation.
- **Failure Risks**:
  - *Split-budget penalty vs. single Sobol' net*: Splitting $n$ into $R=8$ replicates reduces per-net size from $n$ to $n/8$, which costs up to $8^{3/2} / \sqrt{8} = 8\times$ in theoretical smooth RQMC RMSE if the control variate does not compensate. Mitigation: compare explicitly against both single-net Sobol' and $R$-replicate Sobol' so any net-splitting cost is transparently reported, and test $R \in \{4, 8\}$ sensitivity.
  - *Non-additive coupled integrands*: On high-$d$ Genz oscillatory integrands with large non-decaying $c_j$, additive atoms have near-zero correlation with $f$. Stage 2 shrinkage pulls $\hat{\alpha}^{(-r)} \to 0$ to avoid hurting Sobol', transparently exposing the additive-CV failure boundary.
  - *Pitfall avoidance*: Uses exact power-of-two sub-nets via `random_base2` without dropping the first point (avoiding Owen 2020/2026 pitfalls); tests permuted/equal $c_j$ on coupled Genz oscillatory (avoiding low-effective-dimension and coordinate-ordering bias).

---

#### Candidate 2
- **id**: `D2_B`
- **title**: Cross-Fitted Randomized Nystrom Zero-Mean ANOVA-Sobolev Control Variates
- **mechanism**:
  - **Core mathematical structure**: Transfers Randomized Nystrom low-rank kernel approximation from numerical linear algebra ($O(n M^2)$ time) to gradient-free nonparametric control variates on $[0,1]^d$ using an analytically zero-mean ANOVA-Sobolev reproducing kernel.
  - **Exact zero-mean kernel construction**: Let $B_1(x) = x - \frac{1}{2}$ and $B_2(z) = z^2 - z + \frac{1}{6}$ be the first two Bernoulli polynomials. The 1D kernel $\tilde{k}_1(x, y) = \frac{1}{2} B_2(|x - y|) + B_1(x) B_1(y)$ satisfies $\int_0^1 \tilde{k}_1(x, y)\,dx = 0$ for every $y \in [0,1]$. Therefore, the product ANOVA kernel
    $$k_0(u, v) = \prod_{j=1}^d \left(1 + \frac{\gamma}{d}\,\tilde{k}_1(u_j, v_j)\right) - 1$$
    satisfies $\int_{[0,1]^d} k_0(u, v)\,du = 0$ **identically** for every $v \in [0,1]^d$, every $d \ge 1$, and every $\gamma > 0$, while remaining $O(1)$ in `float64` as $d \to \infty$ due to the $\gamma/d$ scaling. Unlike additive bases, $k_0$ captures smooth monotone trends ($B_1$), periodic oscillations ($B_2$), and **all-order multiplicative interactions** simultaneously.
  - **Implementation (`numpy` + `scipy.linalg` + `scipy.stats.qmc`)**:
    1. Draw $n = R \cdot 2^m$ points as $R$ independent scrambled Sobol' replicates (or $R$ plain MC folds for a direct MC-vs-RQMC control-variate comparison).
    2. For each held-out replicate $r$:
       - Subsample $M \ll (R-1)2^m$ landmark points $\{z_1, \dots, z_M\}$ (e.g., $M = \min(64, n/4)$) strictly from training replicates $s \ne r$.
       - Form the $N_{\text{tr}} \times M$ cross-kernel matrix $K_{NM}$ and $M \times M$ landmark kernel matrix $K_{MM}$ using $k_0$.
       - Solve the ridge-regularized Nystrom normal equations $(K_{NM}^\top K_{NM} + \lambda K_{MM} + 10^{-10} I) w^{(-r)} = K_{NM}^\top (f_{\text{tr}} - \bar{f}_{\text{tr}})$ via `scipy.linalg.solve(..., assume_a='pos')`, choosing $\lambda$ on a tiny log-grid via GCV/leave-one-replicate-out error on training replicates.
       - Define the zero-mean control variate $\hat{g}^{(-r)}(u) = \sum_{m=1}^M w_m^{(-r)} k_0(u, z_m)$ and calibrate a shrunk replicate-level gain $\hat{\alpha}^{(-r)}$ on training replicates $s \ne r$.
       - Evaluate $\hat{I}_r^{\text{CV}} = \hat{I}_r(f) - \hat{\alpha}^{(-r)} \hat{I}_r(\hat{g}^{(-r)})$ on held-out replicate $r$.
    3. Return $\frac{1}{R}\sum_{r=1}^R \hat{I}_r^{\text{CV}}$. Strictly unbiased for all finite $n$.
- **Difference from Known Approaches**:
  - Unlike Oates, Girolami, and Chopin (2017) (Stein Control Functionals), `D2_B` requires **no gradients** of $f$ or $\log p$, avoids $O(n^3)$ full Gram matrix inversion via $O(n M^2)$ Randomized Nystrom projection, and exploits the exact analytic zero-mean property of the ANOVA Bernoulli/Sobolev kernel on $[0,1]^d$.
  - Unlike Bayesian Quadrature, which produces a biased posterior-mean point estimate at $O(n^3)$ cost, `D2_B` uses the Nystrom Sobolev surrogate strictly as a cross-fitted control variate, preserving exact unbiasedness and fair compatibility with both plain MC and scrambled Sobol' RQMC.
- **pilot_setup**:
  - Integrands: `smooth_product` ($d \in \{4, 16, 32\}$), `oscillatory_sum` ($d \in \{16, 32\}$), and coupled Genz oscillatory ($d \in \{8, 32\}$, low/moderate frequency $\|c\|_1 \in \{2, 8\}$ and high frequency $\|c\|_1 = 24$ to trigger the failure regime).
  - Budgets: $n \in \{256, 1024, 4096\}$, $R = 8$, Nystrom landmarks $M = 32$.
  - Baselines (identical $n$): `plain_mc_integrate`, scrambled Sobol' RQMC (single net and $R$-replicate), antithetic MC, and `D2_B` applied on plain MC (isolating kernel-CV gain vs. QMC point-set gain).
- **kill_if**:
  - Kill if `D2_B` (on plain MC) fails to reduce RMSE by at least 2x over `plain_mc_integrate` on `smooth_product` ($d=16$) and moderate-frequency Genz oscillatory ($d=8$), OR if `D2_B` (on Sobol') exceeds 2 seconds per run at $n=4096, d=32$.
  - Key falsification control: `D2_B` with an **additive-only** kernel $k_{\text{add}}(u,v) = \frac{1}{d}\sum_{j=1}^d \tilde{k}_1(u_j, v_j)$ vs. the full multiplicative ANOVA kernel $k_0$, testing whether the all-order interaction term actually drives gains on coupled integrands (`smooth_product`, Genz oscillatory) beyond additive stratification.
- **Failure Risks**:
  - *Curse of dimensionality in kernel concentration*: At high $d$ and high oscillation frequency ($\|c\|_1 \gg 2\pi$), the Sobolev-1 RKHS norm of $f$ grows exponentially and $K_{MM}$ becomes poorly predictive of $f$, causing GCV/shrinkage to collapse $\hat{\alpha}^{(-r)} \to 0$. We will report this exact frequency-dimension threshold as a primary failure regime.
  - *Numerical overflow/underflow in product kernel*: Mitigated by computing $\log(1 + \frac{\gamma}{d}\tilde{k}_1(u_j, v_j))$ or keeping $\frac{\gamma}{d} \le 0.5$ so every factor lies strictly in $[0.5, 1.5]$.
  - *Pitfall avoidance*: Exact power-of-two Sobol' sub-nets (`random_base2`, first point retained); closed-form analytic targets only; replicate-level gain shrinkage prevents MC-optimal kernel weights from degrading RQMC.

---

#### Candidate 3
- **id**: `D2_C`
- **title**: Active-Ridge Characteristic-Function Control Variates via Gradient-Free Sliced Inverse Regression
- **mechanism**:
  - **Core mathematical structure**: Transfers **Single-Index / Sliced Inverse Regression (SIR)** from high-dimensional statistics and pairs it with the **exact closed-form characteristic function and moment generating function of linear projections** on $[0,1]^d$. High-dimensional coupled integrands such as `smooth_product` ($\exp(\frac{1}{d}\mathbf{1}^\top u)$) and Genz oscillatory ($\cos(2\pi w_1 + c^\top u)$) have full $d$-dimensional ANOVA effective dimension in axis-aligned coordinates, yet have **effective dimension 1** along a single unknown projection $\theta^\top u$.
  - **Exact analytic expectation of non-additive ridge controls**: For any vector $\theta \in \mathbb{R}^d$ and any frequency $\omega \in \mathbb{R}$ or rate $\lambda \in \mathbb{R}$, the non-additive ridge functions $\cos(\omega \theta^\top u)$, $\sin(\omega \theta^\top u)$, and $\exp(\lambda \theta^\top u)$ have exact closed-form integrals on $[0,1]^d$ computable in $O(d)$ time:
    $$\mathbb{E}[\cos(\omega \theta^\top U)] = \cos\!\left(\frac{\omega}{2}\sum_{j=1}^d \theta_j\right) \prod_{j=1}^d \mathrm{sinc}\!\left(\frac{\omega \theta_j}{2\pi}\right), \quad \mathbb{E}[\sin(\omega \theta^\top U)] = \sin\!\left(\frac{\omega}{2}\sum_{j=1}^d \theta_j\right) \prod_{j=1}^d \mathrm{sinc}\!\left(\frac{\omega \theta_j}{2\pi}\right)$$
    $$\mathbb{E}[\exp(\lambda \theta^\top U)] = \prod_{j=1}^d \frac{e^{\lambda \theta_j} - 1}{\lambda \theta_j}$$
    using `np.sinc` and `np.expm1(x)/x` (exact limit 1 at 0, zero singularity).
  - **Implementation (`numpy` + `scipy.linalg` + `scipy.stats.qmc`)**:
    1. Partition the exact budget $n = R \cdot 2^m$ into $R$ independent scrambled Sobol' replicates (or plain MC folds).
    2. For each held-out replicate $r$:
       - **Direction discovery (gradient-free SIR)**: Using the training replicates $s \ne r$, sort training points by $f(u_i)$ into $H$ equal-sized slices (e.g., $H = 8$), compute the slice mean vectors $\bar{u}_h \in \mathbb{R}^d$, and extract the leading eigenvector $\hat{\theta}^{(-r)}$ of the between-slice covariance matrix $\Sigma_{\text{SIR}} = \frac{1}{H}\sum_{h=1}^H (\bar{u}_h - \bar{u})(\bar{u}_h - \bar{u})^\top$. Unlike linear OLS, SIR detects both monotone ridge directions and symmetric/oscillatory ridge directions where $\mathrm{Cov}(u, f(u)) = 0$.
       - **1D ridge basis fit**: Project training points onto $z_i = (\hat{\theta}^{(-r)})^\top u_i$. Construct a compact centered ridge dictionary $\{\cos(\omega_k z) - \mu_{c,k}, \sin(\omega_k z) - \mu_{s,k}\}_{k=1}^{K_f} \cup \{\exp(\lambda z) - \mu_e\}$ (e.g., $K_f = 4$ harmonics scaled to the empirical span of $z$, plus 1 exponential atom, with exact analytic means $\mu$). Fit ridge-regularized linear coefficients $a^{(-r)}$ on training points to form the zero-mean ridge control $h^{(-r)}(u)$.
       - **Replicate-level gain calibration**: Estimate the shrunk replicate-level RQMC gain $\hat{\alpha}^{(-r)}$ on training replicates $s \ne r$, and evaluate $\hat{I}_r^{\text{CV}} = \hat{I}_r(f) - \hat{\alpha}^{(-r)} \hat{I}_r(h^{(-r)})$ on held-out replicate $r$.
    3. Return $\frac{1}{R}\sum_{r=1}^R \hat{I}_r^{\text{CV}}$. Strictly unbiased for every finite $n$ regardless of how accurately $\hat{\theta}^{(-r)}$ is estimated.
- **Difference from Known Approaches**:
  - Known control variate methods on $[0,1]^d$ (Hickernell et al. 2005, 2017; South et al. 2023) use axis-aligned polynomial/Fourier bases or gradient-based Stein operators. None combines gradient-free Sliced Inverse Regression with the exact analytic characteristic function / MGF of 1D linear projections on $[0,1]^d$ to build a cross-fitted, non-additive, all-order interaction control variate.
  - Directly targets the hardest regime in the research plan: high-dimensional coupled oscillatory integrands where Sobol', LHS, antithetic sampling, and additive control variates all degrade.
- **pilot_setup**:
  - Integrands: `smooth_product` ($d \in \{8, 32\}$), coupled Genz oscillatory ($d \in \{8, 32, 64\}$, varied phase $w_1$ and frequency $\|c\|_1 \in \{2, 6, 16\}$), and `oscillatory_sum` ($d \in \{16, 32\}$, specifically included as the **non-ridge failure-regime stress test**).
  - Budgets: $n \in \{256, 1024, 4096\}$, $R = 8$.
  - Baselines (identical $n$): `plain_mc_integrate`, scrambled Sobol' RQMC (single net and $R$-replicate), antithetic MC, and `D2_A` (additive sparse CV, to contrast axis-aligned vs. ridge-projected control variates).
- **kill_if**:
  - Kill if `D2_C` fails to beat both `plain_mc_integrate` and scrambled Sobol' RQMC on coupled Genz oscillatory at $d = 32$, $\|c\|_1 = 6$, $n = 1024$, OR if its SIR direction cosine similarity $|\cos\angle(\hat{\theta}, c)|$ stays below 0.5 in that regime.
  - Key falsification control: Replace the SIR-discovered direction $\hat{\theta}^{(-r)}$ with a random unit vector $\theta_{\text{rand}}$ (same ridge dictionary, same cross-fitting), verifying that gains come specifically from active-ridge alignment rather than incidental 1D projection noise.
- **Failure Risks**:
  - *Non-ridge / purely additive oscillatory failure*: On `oscillatory_sum` ($\frac{1}{d}\sum_j (\cos(2\pi u_j) + 0.5 u_j^2)$), the cosine terms have no single ridge direction $\theta^\top u$, so `D2_C` can only capture the weak monotone trend $\frac{1}{2d}\sum u_j^2$ while failing to reduce the cosine variance. This is an informative, structural failure regime that cleanly separates `D2_C` from `D2_A`.
  - *High-frequency Nyquist collapse of SIR*: When $\|c\|_1$ is very large relative to $n$, $\cos(2\pi w_1 + c^\top u)$ wraps around multiple periods within each SIR slice, collapsing the slice means $\bar{u}_h \to \frac{1}{2}\mathbf{1}$ so SIR cannot lock onto $c$. Cross-fitted replicate shrinkage safely pulls $\hat{\alpha}^{(-r)} \to 0$ instead of inflating variance, exposing the exact frequency threshold where gradient-free ridge discovery breaks down.
  - *Pitfall avoidance*: Exact power-of-two Sobol' sub-nets (`random_base2`, first point retained); permuted/equal $c_j$ (no favorable Sobol' coordinate ordering); exact closed-form integrals for both targets and ridge control atoms.


후보마다 다음을 따진다.
- 개연성: 트랙 A 후보면 효과가 있을 근거(양자 방법이면 양자 접근의 근거와, 같은 문제를 고전적으로 쉽게 흉내 낼 수 있는지), 트랙 B 후보면 속도·메모리 개선의 근거와 정확도를 지킬 수 있는지, 트랙 C 후보면 정리가 참일 개연성과 의미
- SoTA Baselines 대비 차별성, Known Approaches와 겹치는지, Methodological Pitfalls에 지적된 함정(이미 비판받은 설정이나 비현실적 가정)을 그대로 밟지 않는지
- 실패 위험과 파일럿으로 확인할 수 있는지. kill_if와 이를 시험할 반증 대조군이 구체적이고 실제로 잴 수 있는지
- 지난 실행에서 버려진 것과 같은 아이디어인지. 같다면 그때의 이유를 피하는 방법이 있는지

그리고 판정을 하나 고른다.
- accept: 이대로 파일럿에 올릴 만하다
- revise: 고치면 쓸 만하다. 무엇을 어떻게 고쳐야 하는지 request에 구체적으로 적는다
- reject: 고쳐도 가망이 없다
이번이 마지막 판정이다. revise는 쓸 수 없다. 완벽하지 않아도 지금 내용으로 accept나 reject를 정한다.

출력 끝에 아래 형식의 ```json 블록을 하나 둔다. 모든 후보를 빠짐없이 넣는다.
```json
{"verdicts": [{"id": "D1_A", "verdict": "accept|revise|reject", "reason": "한두 줄", "request": "revise일 때만"}]}
```


## 너의 답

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


