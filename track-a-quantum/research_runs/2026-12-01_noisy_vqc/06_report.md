Bash was blocked, so I read the source and result files with the Read tool. Below is the final report.

# Final report: noisy finite-shot 4 to 6 qubit variational quantum classifiers against classical kernel and Fourier baselines

## 1. Research question and conclusion

The question was whether an improved quantum classifier beats tuned classical baselines on the periodic phase-correlation task at 4 and 6 qubits, under finite shots and depolarizing noise. No tested quantum classifier beat the classical models. The strongest model that does not know which coordinates interact is the classical group-sparse Fourier model D2_A, with 0.970 final-test accuracy at 6 qubits. The quantum circuit that was given the generator's coupled pairs (D2_C) is matched by a classical model given the same pairs. The Bell-readout candidate (D1_A) was shown to lead only a local-readout control that wastes shots, so its claimed shot-efficiency advantage is not established. At 256 to 1024 shots and gate noise p = 0.01, the shallow circuits move by a few points or less, apart from the 256-shot drops in section 3.3.

## 2. What was done

**Task.** The generator in `src/vqc_baseline.py:15-24` draws angles uniformly on `[0, 2*pi)`. The label is `y = [cos(x0 - x1) * cos(x2 - x3) + 0.5 * cos(x4 - x5) >= 0]`, and the last term is present only at 6 qubits. The label depends on phase differences inside fixed coordinate pairs, (0,1), (2,3) and (4,5). Training labels carry a 5% random flip. Validation and final-test labels are clean, so the analytic rule (BASE_1) scores 1.0 (`evaluation/prepare.py:17-18`). There are 200 training points, with 60- and 120-point subsets, one 100-point validation draw and one separate 100-point final-test draw per qubit count (`evaluation/prepare.py:15-19,39-47`).

**Terms used throughout.**
- A shot is one circuit execution followed by one measurement of all qubits. With 256 shots, each feature is an average over 256 measured bit strings.
- Gate-local depolarizing noise with rate p replaces a gate's output with `(1 - p) * rho + p * I/2^k (x) Tr_k(rho)` after every 1- or 2-qubit gate, including basis-change gates (`src/common.py:80-109`). For example, at p = 0.01 each gate mixes 1% of the state into a locally random state.
- A classical twin computes the same features a quantum model would estimate, but exactly and in closed form or by noiseless simulation. It then fits the same readout. Any gap between a model and its twin is therefore due to shots and noise, not to the feature choice.
- Ridge readout is linear least squares with a penalty on the size of the weights. In this study the penalty is chosen by 5-fold cross-validation on the training split only (`src/common.py:31-47`).

**Candidates.**
- **D1_A, Bell-pair readout** (`src/models/d1a_bell_readout.py`). Each qubit gets `RY(x_q)`, so the state is a product state. The qubits are split into disjoint pairs. A perfect matching is one way of doing this split; at 4 qubits there are three, for example {(0,1),(2,3)}. Each pair is measured in the Bell basis by applying CNOT(i->j), then H on i, then a Z measurement. One shot then gives both `<ZZ>` and `<XX>` for the pair, and `<ZZ> + <XX> = cos(xi - xj)` and `<ZZ> - <XX> = cos(xi + xj)`. The features are products of these quantities over the pairs of each matching, with shots split evenly across all matchings. That gives 24 features at n = 4 and 390 at n = 6 (`04_main/A_iter_01/seed_0/result/D1_A*/predictions.json`, key `n_features`). Controls:
  - D1_A_local (`src/models/d1a_local_ablation.py`) estimates the same features from local Z-basis and X-basis measurements without CNOTs.
  - D1_A_twin (`src/models/d1a_exact_twin.py`) computes the same features as exact cosines.
- **D2_A, group-sparse Fourier model (classical)** (`src/models/d2a_group_lasso.py`). Each integer frequency vector w with entries in {-1, 0, 1} contributes the pair `(cos(w.x), sin(w.x))`. That is 40 pairs at n = 4 and 364 at n = 6. Logistic regression with a group-lasso penalty either keeps or drops each (cos, sin) pair as a unit. The penalty is chosen by 5-fold cross-validation on the training split.

  The target is a sum of three such frequencies at n = 6, because `cos(a)cos(b) = [cos(a+b) + cos(a-b)]/2`. With 200 training points, D2_A keeps exactly 3 of 364 groups at n = 6 (`04_main/A_iter_01/seed_0/result/D2_A@n6/predictions.json`, keys `active_groups`, `n_groups`). With 60 points it keeps 127 (`.../D2_A@n6_ntr60/predictions.json`, key `active_groups`).
- **D2_C, Walsh-Hadamard parity classifier** (`src/models/d2c_fwht_parity.py`). The circuit applies H and `RZ(x_q)` on every qubit, then CNOT(2k -> 2k+1), then `RY(pi/2)` on the control qubits. One Z-basis shot batch per input is turned into all `2^n - 1` multi-qubit Z parities by a Walsh-Hadamard transform. This is a fixed linear map from the bit-string histogram to parity averages. For example, the parity of bits 0 and 1 is +1 when the two bits agree.

  The CNOT layout uses exactly the generator's coupled pairs, so the model carries prior knowledge of the task (`src/models/d2c_fwht_parity.py:23`). With these features, a least-squares fit reproduces the noiseless target with `R^2 = 1.0` at n = 4 and n = 6 (`04_main/A_iter_01/seed_0/result/D2_C@n4_exact/predictions.json` and `D2_C@n6/predictions.json`, key `extra.exact_target_r2`). Controls:
  - D2_C_xy (`src/models/d2c_unentangled_xy.py`): no CNOT, per-qubit X/Y readout, all Pauli products as features.
  - D2_C_all (`src/models/d2c_all_matchings.py`): the same circuit repeated over all perfect matchings, which removes the pairing prior.
  - D2_C_twin and D2_C_all_twin: the exact noiseless features.

**Baselines.**
- BASE_2 is an RBF kernel on the raw angles.
- BASE_3 is an RBF kernel on `(cos x, sin x)`, so that angles 0 and 2*pi are close.
- BASE_4 is ridge regression on the same Fourier basis as D2_A.
- BASE_5 is the original 1-layer VQC.
- BASE_7 is a fidelity quantum kernel. Its kernel entry is the probability of returning to `|0...0>` after `U(x')^dag U(x)`.
- BASE_8 is a projected quantum kernel: an RBF kernel on the single-qubit X, Y and Z expectations.
- BASE_6 (multi-layer data re-uploading VQC) ran only in the pilot.

**Iterations** (`04_main/notes.md:1-4`).
- Iteration 1 ran the pre-registered rejection tests (`kill_if`).
- Iteration 2 added D2_C_all to remove the pairing prior.
- Iteration 3 added D2_C_twin.
- Iteration 4 ran the prior-free quantum models at 60 and 120 training points.

## 3. Results

All numbers in this section are final-test means over seeds 1000 to 1002 from `04_main/final_test.md`, cited by line, unless marked "val". Val values come from the same file's validation column. "pp" means percentage points.

**3.1 Main comparison at 1024 shots, no noise**

| Model | n = 4, 200 train | n = 6, 200 train | n = 6, 120 train | n = 6, 60 train |
|---|---|---|---|---|
| BASE_3 periodic RBF | 0.640 (L7) | 0.653 (L9) | 0.553 (L10) | 0.420 (L11) |
| BASE_4 Fourier ridge | 0.750 (L12) | 0.620 (L13) | 0.617 (L14) | 0.567 (L15) |
| BASE_5 naive VQC | 0.550 (L16) | not run | not run | not run |
| BASE_7 fidelity kernel | 0.700 (L17) | 0.680 (L18) | not run | 0.490 (L19) |
| BASE_8 projected kernel | 0.717 (L20) | 0.707 (L22) | 0.677 (L23) | 0.633 (L24) |
| D1_A Bell readout | 0.873 (L25) | 0.757 (L28) | 0.700 (L29) | 0.673 (L30) |
| D1_A_twin | 0.880 (L39) | 0.747 (L40) | 0.680 (L41) | 0.673 (L42) |
| D2_C_all (no pairing prior) | 0.873 (L55) | 0.723 (L57) | 0.707 (L58) | 0.660 (L59) |
| D2_C_all_twin | 0.880 (L63) | 0.770 (L64) | not run | not run |
| **D2_A group-sparse Fourier** | **0.933 (L43)** | **0.970 (L45)** | **0.940 (L46)** | **0.777 (L47)** |
| D2_C (pairing prior) | 0.937 (L48) | 0.890 (L52) | 0.860 (L53) | 0.717 (L54) |
| D2_C_twin (pairing prior) | 0.960 (L68) | 0.907 (L70) | 0.870 (L71) | 0.710 (L72) |

- Without the pairing prior, D2_A is the best model in every column.
- The prior-free quantum models (BASE_7, BASE_8, D1_A, D2_C_all) are 21 to 29 pp below D2_A at n = 6 with 200 training points (L18, L22, L28, L57 against L45).
- Each quantum model lands within 2.3 pp of its own classical twin at n = 4 and within 4.7 pp at n = 6. For example, D1_A is 0.757 against 0.747 for D1_A_twin, and D2_C_all is 0.723 against 0.770 for D2_C_all_twin.
- D2_C is 0.937, 0.890, 0.860 and 0.717 across the four columns, against 0.960, 0.907, 0.870 and 0.710 for D2_C_twin.
- At n = 4 with 60 training points, D2_C reaches 0.917 (L50), D2_C_twin 0.930 (L69), D2_A 0.867 (L44) and D1_A 0.827 (L26).

**3.2 Pre-registered rejection tests (`02_ideation/02_selected.json:59,67,76`)**

- **D2_A** had to beat both BASE_3 and BASE_4 by at least 3 pp at n = 6. Against the stronger of the two, it leads by:
  - 31.7 pp at 200 training points (0.970 against 0.653, L45 and L9),
  - 32.3 pp at 120 (0.940 against 0.617, L46 and L14),
  - 21.0 pp at 60 (0.777 against 0.567, L47 and L15).

  It passes.
- **D1_A** had to beat D1_A_local by at least 2 pp at 256 shots.
  - At 256 shots: 0.857 against 0.740, +11.7 pp (L27, L32); val 0.800 against 0.713.
  - At 256 shots with p = 0.01: 0.870 against 0.813, +5.7 pp (L37, L35).
  - At 1024 shots: 0.873 against 0.857, +1.7 pp (L25, L31).
  - At n = 6: 0.757 against 0.647, +11.0 pp (L28, L33).

  The control is defective (section 4, item 1), so this pass does not support the hypothesis. The companion clause was never measured: the shot count at which D1_A comes within 1 pp of its twin, compared with BASE_6 and BASE_7 at matched shots.
- **D2_C** had to beat D2_C_xy by at least 5 pp in exact simulation, and not fall below BASE_3 at p = 0.01.
  - Exact simulation at n = 4: 0.960 against 0.770, +19.0 pp (L49, L74); val +22.7 pp.
  - At p = 0.01, D2_C scores 0.950 at n = 4 and 0.910 at n = 6 (L65, L67), against 0.640 and 0.653 for BASE_3 (L7, L9).

  The nominal pass is explained by the pairing prior (section 4, item 3). No exact-simulation X/Y comparison was run at n = 6.

**3.3 Finite shots and noise**

At n = 4:

| Model | exact | 1024 shots | 256 shots | 1024 shots, p = 0.01 | 256 shots, p = 0.01 |
|---|---|---|---|---|---|
| D2_C | 0.960 (L49) | 0.937 (L48) | 0.883 (L51) | 0.950 (L65) | 0.917 (L66) |
| D1_A | not run | 0.873 (L25) | 0.857 (L27) | 0.880 (L36) | 0.870 (L37) |
| D1_A_local | not run | 0.857 (L31) | 0.740 (L32) | 0.853 (L34) | 0.813 (L35) |
| D2_C_all | not run | 0.873 (L55) | 0.847 (L56) | 0.887 (L60) | 0.860 (L61) |

At n = 6, adding p = 0.01 noise at 1024 shots moves:
- D1_A from 0.757 to 0.750 (L28, L38),
- D2_C from 0.890 to 0.910 (L52, L67),
- D2_C_all from 0.723 to 0.753 (L57, L62),
- D2_C_xy from 0.667 to 0.633 (L75, L77).

Cutting shots from 1024 to 256 has a larger effect than p = 0.01 gate noise. The largest drop is in the local-readout control, which spreads its shots over the most measurement settings: 12 settings at 21 shots each (`04_main/A_iter_01/seed_0/result/D1_A_local@n4_s256/resources.json`, keys `n_settings`, `shots_per_setting`). Linear ridge readout absorbs the uniform contraction that depolarizing noise applies to these shallow-circuit features.

**3.4 Validation against final test**

Most cases agree within a few points. The largest drops from validation to final test are all at n = 6:
- D2_C_twin with 60 training points: 0.813 to 0.710 (L72),
- D2_C with 60: 0.803 to 0.717 (L54),
- BASE_3 with 120: 0.630 to 0.553 (L10),
- BASE_8 with 120: 0.753 to 0.677 (L23).

At n = 6 with 60 training points the ranking flips. On validation, D2_C (0.803) and D2_C_twin (0.813) lead D2_A (0.713). On the final test, D2_A (0.777) leads both (L47, L54, L72). Fifteen of 73 cases dropped by more than three times their final standard error. That error measures only seed-to-seed variation on a single 100-point test draw, so it leaves out the sampling error of the test draw itself. All hyperparameters were chosen by cross-validation on the training split (`src/common.py:31-47`, `src/models/d2a_group_lasso.py:46-58`).

**3.5 Pilot only.** BASE_6, the 2-layer data re-uploading VQC, scored 0.52 in 61.1 s in the pilot (`03_pilot/pilot_table.md:10`) and was not carried into the main iterations.

## 4. Audit findings and judgment

**Fatal 1 (local-readout control wastes shots): accepted.** `src/models/d1a_local_ablation.py:30-33` runs every Z/X setting separately for every matching and divides the shots by `len(M) * 2^(n/2)`. That is 12 settings at n = 4 and 120 at n = 6 (`.../D1_A_local@n4_s256/resources.json` and `.../D1_A_local@n6/resources.json`, key `n_settings`).

Each setting assigns the same basis to both qubits of a pair. The full-register basis strings are therefore exactly the strings with an even number of X's, which is `2^(n - 1)`: 8 at n = 4 and 32 at n = 6. For example, ZZZZ and XXXX occur in all three matchings at n = 4. A local readout that measures each distinct basis once and reuses the outcomes across matchings would get 1.5 times more shots per basis at n = 4 and 3.75 times more at n = 6. The realized totals also differ: 252 shots against 255 at n = 4, 256 shots (`.../D1_A@n4_s256/resources.json`, key `shots_per_setting` = 85 over 3 settings; `.../D1_A_local@n4_s256/resources.json`, 21 over 12).

The +11.7 pp lead in section 3.2 is measured against this weakened control, so it cannot support a Bell-readout shot-efficiency claim. The conclusion in section 1 states this.

**Fatal 2 (D1_A_twin is not an upper bound): accepted.** `src/models/d1a_exact_twin.py:2` calls the twin an upper bound. The twin fits a separate ridge model on exact features, and exact features do not bound the accuracy of a separately fitted classifier. On validation, D1_A scores 0.843 and its twin 0.820 (`04_main/final_test.md:25,39`, validation column). In this report the twin is used only as the exact-feature reference. The accuracy ceiling for this task is BASE_1 = 1.0 (L5). This changes no comparison in section 3.1: D1_A and its twin agree within 2 pp at every size (L25 to L30 against L39 to L42).

**Fatal 3 (D2_C's gap does not show an entanglement effect): accepted.** The CNOT layout in `src/models/d2c_fwht_parity.py:23,34-35` is placed on the generator's coupled pairs. D2_C_xy instead fits 80 Pauli features with no pairing (`.../D2_C_xy/predictions.json`, key `n_features`), against 15 for D2_C. Removing the prior (D2_C_all) lowers n = 6 accuracy from 0.890 to 0.723 (L52, L57). The classical D2_C_twin matches or exceeds D2_C in four of five settings and is within 0.7 pp in the fifth (section 3.1). D2_C is reported as a circuit built with knowledge of the generator, and no part of its result is attributed to entanglement.

**Major findings, briefly.**
- Coverage gaps (auditor 1, items 2 and 3; auditor 2, item 3): accepted and listed in section 5.
- BASE_7 and BASE_8 record circuit counts for one kernel bandwidth while tuning over three, and BASE_7 spends its shot budget per kernel entry (`src/models/base7_fidelity_kernel.py:48-60`): accepted. Neither model is a contender in section 3.1, so no conclusion depends on it.
- Parallel execution with `xargs -P 6` (`04_main/A_iter_01/run.sh:62`) breaks the single-process timing rule: accepted. Wall times are therefore not used as evidence in this report.
- A stale prediction file could survive a failed rerun (auditor 2, item 6): accepted as a harness weakness. Every scored case passed the guard with 3 seeds (`04_main/final_test.md`, guard column), and the final-test predictions carry distinct final IDs.
- D2_A builds its penalty grid from all training labels before splitting into inner folds (`src/models/d2a_group_lasso.py:47`): accepted as a minor leak inside the training split. Test labels are not involved.

## 5. Limitations and next steps

What was not established:
1. A Bell-readout shot advantage over a local readout that measures each of the `2^(n - 1)` distinct bases once and shares the outcomes across matchings, at equal realized shot totals.
2. BASE_6, the multi-layer data re-uploading VQC, in the main runs. Training by finite differences was too slow for the 5-minute limit at n = 6.
3. Noise and 256-shot behavior for BASE_5, BASE_7 and BASE_8. The p = 0.005 regime (`n4_p005_noisy`) was never run, and n = 6 has no exact or 256-shot regime.
4. The D2_C X/Y control in exact simulation at n = 6. The pre-registered RY-only ablation with no CNOT was not run.
5. Test-sample uncertainty. Each qubit count has one 100-point validation draw and one 100-point final draw, so reported standard errors cover only seed variation.
6. Any task other than this one generator, where the target lies exactly in the even cosine products that D1_A and D2_C_all span, and in a 3-group subset of the Fourier set D2_A searches.
7. Scaling. D1_A and D2_C_all grow with the number of perfect matchings, `(n - 1)!!` (15 at n = 6, 105 at n = 8). D2_A and BASE_4 grow as `3^n`.

Next steps:
- Rewrite D1_A_local to use `2^(n - 1)` shared settings with equal realized shots, and rerun the 256-shot test at n = 4 and n = 6.
- Use several independent test draws, or a larger test set, to separate test-draw error from seed error.
- Run the prior-free models on a generator whose coupled pairs are randomized per dataset, so that no model can hard-code the pairing.

## 6. Reproduction

- Base commit: `54dc78b27928dafc1927f21b1beb52a1af2fc3b8`. Iteration commits: 4d39b2e (A1), a81da0a (A2), ba34ed5 (A3), 5873ba5 (A4).
- Environment: Python 3.11.15, numpy 2.4.6, scipy 1.17.1, CPU only, `OMP_NUM_THREADS=1` per process (`04_main/A_iter_01/run.sh:9`).
- Inputs are written by `research_runs/2026-12-01_noisy_vqc/evaluation/prepare.py` and read from `evaluation/inputs/<regime>/`.
- Run one model: `python src/models/<script>.py <result_dir> <regime>`. For the twin, use `python src/models/d2c_fwht_parity.py <result_dir> <regime> twin`.
- Run one iteration: `AR_SEED=<s> bash research_runs/2026-12-01_noisy_vqc/04_main/A_iter_0<k>/run.sh <result_dir>`. Validation used seed folders `seed_0` to `seed_2`; the final test used seeds 1000 to 1002 (`04_main/final_test.md:1`).
- Scoring is done by the controller with `evaluation/metrics.py`.

## 검토 기록

검토: agy/neon. 수치와 결론을 결과 파일과 대조해 고친 곳 1개.
- "- The prior-free quantum models (BASE_7, BASE_8, D1_A, D2_C_all) are 21 to 25 pp below D2_A at n = 6 with 200 training points (L18, L22, L28, L57 against L45)." → "- The prior-free quantum models (BASE_7, BASE_8, D1_A, D2_C_all) are 21 to 29 pp below D2_A at n = 6 with 200 training points (L18, L22, L28, L57 against L45)." (04_main/final_test.md: L45 D2_A@n6 = 0.970 vs L28 D1_A@n6 = 0.757 (21.3 pp), L57 D2_C_all@n6 = 0.723 (24.7 pp), L22 BASE_8@n6 = 0.707 (26.3 pp), and L18 BASE_7@n6 = 0.680 (29.0 pp).)
