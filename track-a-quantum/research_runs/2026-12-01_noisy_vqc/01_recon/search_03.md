SUMMARY:

I found no verified published state-of-the-art accuracy for this repository’s periodic phase-parity generator. The closest comparisons use synthetic XOR or Fourier-defined curves. The strongest task-specific finding is analytic: the clean decision boundary is a sparse Fourier model, and the generator’s default independent label flips imply **95% population Bayes accuracy**. A finite test split can yield a different score. [Dataset generator, label rule and `noise_flip`](<repo>/src/vqc_baseline.py:8)

DISCOVERY:

- **Closest classical accuracy benchmark.** On synthetic XOR defined by the signs of two informative axes, the tuned quantum kernel averaged **2.6 percentage points below** the best classical comparator per setting. RBF SVM ranked first across the full synthetic sweep, which also included linear and quantum-generated tasks. The preprint used nested cross-validation and comparable tuning grids. **Opened and verified.** [Bhalgami, 2026, *Empirical Evaluation of Quantum Kernel Methods for Classification*, arXiv:2610.42029, Tables 1–2 and 6](https://arxiv.org/abs/2610.42029)

- **Benchmark families and methodological cautions.** Bowles et al. benchmarked linear separation, MNIST variants, bars and stripes, hidden manifolds, hyperplanes, and Fourier-defined curves. Classical baselines exceeded **90% test accuracy** on the hardest two-curves settings while the quantum models struggled. Across the suite, removing entanglement often preserved or improved results. The authors also show how reporting only the strongest quantum configuration can bias comparisons. **Opened and verified.** [Bowles, Ahmed & Schuld, 2024, *Better than classical? The subtle art of benchmarking quantum machine learning models*, arXiv:2403.07059, Fig. 5 and Sec. V.A](https://arxiv.org/pdf/2403.07059)

- **Classical Fourier controls.** Gaussian random Fourier features approximate a Euclidean RBF kernel. Multivariate Fourier-series features can instead preserve the angular wraparound of this task. In the repository, the cosine product expands into the sum and difference harmonics of the phase differences, and the larger variant adds one cosine. A train-fitted integer-frequency model can therefore test whether the gain comes from periodic features. **Opened and verified.** [Rahimi & Recht, 2007, *Random Features for Large-Scale Kernel Machines*, Sec. 3](https://pages.cs.wisc.edu/~brecht/papers/07.rah.rec.nips.pdf), [Tompkins & Ramos, 2020, *Periodic Kernel Approximation by Index Set Fourier Series Features*](https://proceedings.mlr.press/v115/tompkins20a.html), [dataset rule](<repo>/src/vqc_baseline.py:18)

- **Data re-uploading.** On synthetic circle data, a single-qubit re-uploading classifier tied the default SVC at **97%**. On wavy lines it reached **94%**, versus **95%** for the default neural network and **82%** for the default SVC. These are best-run results. Re-uploading depth, qubit count, entanglement and fidelity loss were already varied in the original study. **Opened and verified.** [Pérez-Salinas et al., 2020, *Data re-uploading for a universal quantum classifier*, DOI 10.22331/q-2020-02-06-226, Table 5](https://upcommons.upc.edu/server/api/core/bitstreams/7badf987-3bad-420b-90ea-57af674367da/content#page=14)

- **Projected quantum kernels.** Huang et al. reported an accuracy gap above **20%** at larger simulated sizes on labels expressly engineered to favor the projected kernel. A later benchmark found no clear overall advantage and identified input bandwidth, regularization, projection observables and outer-kernel length scale as influential choices. Its classification metric was ROC-AUC. **Opened and verified.** [Huang et al., 2021, *Power of data in quantum machine learning*, DOI 10.1038/s41467-021-22539-9, Fig. 4](https://almuhammadi.com/sultan/QML_paper/2021_Huang_Power%20of%20Data%20in%20QML_Nature.pdf#page=7), [Schnabel & Roth, 2025, *Quantum kernel methods under scrutiny*, DOI 10.1007/s42484-025-00273-5, Secs. 4–5](https://doi.org/10.1007/s42484-025-00273-5)

- **Finite shots and depolarization.** On one four-feature XOR setting with \(n=100\) and bandwidth fixed across noise conditions within each fold, accuracy was **69%** with exact noiseless evaluation, **63%** with 1,024 shots alone, and **55%** with 1,024 shots plus depolarization at \(p=0.01\). Separately, layerwise Pauli noise has a theoretical concentration bound for both fidelity and projected kernels. **Opened and verified.** [Bhalgami, 2026, arXiv:2610.42029, Table 10](https://arxiv.org/abs/2610.42029), [Thanasilp et al., 2024, *Exponential concentration in quantum kernel methods*, DOI 10.1038/s41467-024-49287-w, Theorem 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11189509/)

- **Depth and Fourier surrogates.** Repeated encoding can enlarge the accessible frequency spectrum, while the full circuit limits the coefficients it can realize. Classical random Fourier surrogates have conditional risk-gap guarantees for some quantum classifiers and kernels. Frequency sampling matters when testing whether a surrogate can match the circuit. **Opened and verified.** [Schuld, Sweke & Meyer, 2021, *Effect of data encoding on the expressive power of variational quantum-machine-learning models*, DOI 10.1103/PhysRevA.103.032430](https://harvest.aps.org/v2/journals/articles/10.1103/PhysRevA.103.032430/fulltext#page=1), [Sahebi et al., 2025, *On Dequantization of Supervised Quantum Machine Learning via Random Fourier Features*, arXiv:2505.15902](https://cds.cern.ch/record/2940033/files/2505.15902.pdf)

- **Discrete parity lead.** IEEE search metadata mentions an \(N\)-bit parity comparison. The publisher page failed to open, so the authors, settings and scores remain **unverified**. [*Empirical Analysis of Quantum vs. Classical Kernels*, 2026, DOI 10.1109/NQComp68334.2026.11497688](https://doi.org/10.1109/NQComp68334.2026.11497688)

NEXT:

Tune raw RBF ridge, RBF ridge on sine/cosine coordinates, and a train-fitted Fourier model with interaction frequencies on the same splits. Cross exact versus finite shots with noiseless versus gate-level depolarization. The current VQC applies a global probability contraction before binomial sampling. That contraction preserves hard predictions at a fixed midpoint threshold under exact evaluation. [Noise implementation](<repo>/src/vqc_baseline.py:69), [RBF ridge implementation](<repo>/src/vqc_baseline.py:90)

VERDICT:

The literature supports testing whether a shallow quantum model is more sample-efficient on this generator. The exact classical Fourier representation limits what a win over raw-coordinate RBF alone can establish. The local pilot remains unmeasured.

## 검색어

- `Bowles Ahmed Schuld Better than classical quantum machine learning models benchmarking 2024 2025 hidden manifold parity Fourier accuracy`
- `quantum machine learning periodic parity classification Fourier baseline Schuld data encoding 2021 Perez Salinas data reuploading classifier circles accuracy`
- `Huang power data quantum machine learning projected quantum kernel classical Fourier baseline 2021 benchmarking quantum kernel 2024 2025`
- `Fourier surrogate quantum machine learning classical random Fourier features dequantizing variational quantum machine learning models 2024 2025 Sweke`
- `Pérez-Salinas Data re-uploading for a universal quantum classifier Table circle 2020 accuracy SVM`
- `Schuld Sweke Meyer effect data encoding expressive power variational quantum machine learning 2021 Fourier`
- `Thanasilp exponential concentration quantum kernel methods depolarizing noise shot 2024 projected kernel`
- `2026 benchmarking quantum machine learning classical RBF projected quantum kernel finite shots noise parity periodic accuracy arxiv`
- `"Empirical Analysis of Quantum vs. Classical Kernels" "parity" author 11497688`
- `Havlicek supervised learning quantum enhanced feature spaces synthetic classification accuracy shots 2019 100 percent`
- `classical periodic kernel torus Fourier features periodic data classification kernel exp sine squared Rahimi Recht random features large scale kernel machines`
- `"11497688" "Empirical Analysis" quantum kernels authors parity NQComp`
- `quantum classification "phase correlation" "parity" variational cos benchmark periodic torus 4 6 qubits classification`