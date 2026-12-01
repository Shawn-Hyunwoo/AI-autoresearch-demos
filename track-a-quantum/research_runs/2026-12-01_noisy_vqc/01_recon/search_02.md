### Task Context

The target benchmark in [vqc_baseline.py](file://<repo>/src/vqc_baseline.py#L8-L25) is a 4-feature and 6-feature binary classification task on the periodic domain `[0, 2*pi)^d`, where `signal = cos(x_0 - x_1) * cos(x_2 - x_3)` (plus `0.5 * cos(x_4 - x_5)` for 6 features), `y = (signal >= 0)`, with 5% label flip noise (giving a Bayes-optimal accuracy ceiling of 0.95). Because the target is a low-degree multivariate trigonometric polynomial on a torus, classical Fourier and kernel baselines are directly aligned with the problem structure, while naive Euclidean RBF kernels lose periodicity at the `[0, 2*pi)` boundary.

---

### 1. Classical SoTA and Classical Surrogates for Similar Tasks

- **Random Fourier Features (RFF) for shift-invariant kernels**: Maps inputs `x` into randomized cosine features `z(x) = sqrt(2/D) cos(omega^T x + b)` via Bochner's theorem, enabling linear solvers to approximate shift-invariant kernels (such as RBF or periodic kernels) with uniform convergence bounds.
  - Source: Ali Rahimi, Benjamin Recht (2007), "Random Features for Large-Scale Kernel Machines", NeurIPS 2007, https://papers.nips.cc/paper/2007/hash/013a006f03dbc5392effeb8f18fda755-Abstract.html
  - Verification: Verified (summary via web search)

- **Classical surrogates for data re-uploading VQCs**: Demonstrates that trained parameterized quantum circuits and data re-uploading models can often be replaced at inference time by efficiently extracted classical trigonometric/Fourier surrogates, finding no intrinsic performance or trainability advantage on the explored tasks and concluding that any advantage must come from inductive bias.
  - Source: Franz J. Schreiber, Jens Eisert, Johannes Jakob Meyer (2023), "Classical surrogates for quantum learning models", *Physical Review Letters* 131, 100803, arXiv:2206.11740 (https://arxiv.org/abs/2206.11740)
  - Verification: Verified (abstract/summary via web search)

- **Classically approximating VQCs with RFF**: Uses the Fourier series representation of Hamiltonian-encoded VQCs to sample frequencies via RFF and construct a low-dimensional classical kernel that closely approximates exponentially large quantum feature spaces for standard encodings.
  - Source: Jonas Landman, Slimane Thabet, Constantin Dalyac, Hela Mhiri, Elham Kashefi (2022), "Classically Approximating Variational Quantum Machine Learning with Random Fourier Features", arXiv:2210.13200 (https://arxiv.org/abs/2210.13200)
  - Verification: Verified (abstract/summary via web search)

- **Necessary and sufficient conditions for RFF dequantization**: Establishes formal conditions under which classical RFF can and cannot efficiently dequantize variational quantum machine learning models, providing circuit design constraints needed to avoid trivial classical simulability.
  - Source: Ryan Sweke, Erik Recio-Armengol, Sofiene Jerbi, Elies Gil-Fuster, Bryce Fuller, Jens Eisert, Johannes Jakob Meyer (2025), "Potential and limitations of random Fourier features for dequantizing quantum machine learning", *Quantum* 9, 1640, arXiv:2309.11647 (https://arxiv.org/abs/2309.11647)
  - Verification: Verified (abstract/summary via web search)

- **Classical SoTA baselines (tuned MLPs and SVMs) on QML classification suites**: Across 160 binary classification datasets from 6 synthetic task families, out-of-the-box and grid-search-tuned classical models (MLPs, RBF-kernel SVMs) systematically matched or outperformed 12 popular variational quantum classifiers and quantum kernel methods. Exact per-dataset accuracy tables were not opened directly (unverified).
  - Source: Joseph Bowles, Shahnawaz Ahmed, Maria Schuld (2024), "Better than classical? The subtle art of benchmarking quantum machine learning models", arXiv:2403.07059 (https://arxiv.org/abs/2403.07059)
  - Verification: Verified for main claims and benchmark structure (abstract/summary via web search); exact numerical accuracy tables unverified

---

### 2. Representative Benchmark Groups and Methodological Criticisms

- **Standard QML benchmark suites and entanglement ablation critique**: Bowles et al. introduced `qml-benchmarks` (6 synthetic binary classification families including `hidden_manifold` and `two_curves`, totaling 160 datasets). They criticized narrow experimental designs, untuned classical baselines, and hype, showing that removing entanglement from quantum classifiers often left accuracy unchanged or improved it.
  - Source: Joseph Bowles, Shahnawaz Ahmed, Maria Schuld (2024), "Better than classical? The subtle art of benchmarking quantum machine learning models", arXiv:2403.07059 (https://arxiv.org/abs/2403.07059)
  - Verification: Verified (abstract/summary via web search)

- **Power of data and geometric difference critique**: Showed that access to training data allows classical models to match or beat quantum models even on classically hard quantum-generated functions, unless the "geometric difference" `g` between quantum and classical kernels is large; naive full-space fidelity kernels often lose to classical baselines as qubit count grows.
  - Source: Hsin-Yuan Huang, Michael Broughton, Masoud Mohseni, Ryan Babbush, Sergio Boixo, Hartmut Neven, Jarrod R. McClean (2021), "Power of data in quantum machine learning", *Nature Communications* 12, 2631, arXiv:2011.01938 (https://arxiv.org/abs/2011.01938)
  - Verification: Verified (abstract/summary via web search)

- **Inductive bias and measurement bottleneck critique**: Proved that an exponentially large Hilbert space does not yield generalization by itself; quantum kernels require an inductive bias concentrated on a low-dimensional RKHS subspace of classically hard functions, and finite-shot measurement precision can erase potential speedups.
  - Source: Jonas M. Kubler, Simon Buchholz, Bernhard Scholkopf (2021), "The Inductive Bias of Quantum Kernels", NeurIPS 2021 (Vol. 34, pp. 12661-12673), arXiv:2106.03747 (https://arxiv.org/abs/2106.03747)
  - Verification: Verified (abstract/summary via web search)

- **Trainability versus classical simulability critique**: Argued across many hardware-efficient and problem-inspired ansatzes that architectures with a provable absence of barren plateaus restrict dynamics to polynomially sized subspaces, which often makes them classically simulable once data is acquired.
  - Source: M. Cerezo et al. (2023), "Does provable absence of barren plateaus imply classical simulability? Or, why we need to rethink variational quantum computing", arXiv:2312.09121 (https://arxiv.org/abs/2312.09121)
  - Verification: Verified (abstract/summary via web search)

---

### 3. Quantum Methods Related to the Proposal and Reported Findings

- **Variational quantum classifiers and quantum kernel estimators**: Foundational demonstration of both a variational quantum classifier (VQC) and a quantum kernel estimator (QKE) on superconducting hardware using entangling feature maps (such as ZZ feature maps) for non-linearly separable synthetic classification tasks.
  - Source: Vojtech Havlicek, Antonio D. Corcoles, Kristan Temme, Aram W. Harrow, Abhinav Kandala, Jerry M. Chow, Jay M. Gambetta (2019), "Supervised learning with quantum-enhanced feature spaces", *Nature* 567, 209-212, arXiv:1804.11326 (https://arxiv.org/abs/1804.11326)
  - Verification: Verified (abstract/summary via web search)

- **Data re-uploading universal quantum classifier**: Introduced alternating data-encoding and trainable variational blocks so even a single qubit acts as a universal classifier, with multi-qubit entanglement improving representation efficiency on multi-dimensional classification tasks.
  - Source: Adrian Perez-Salinas, Alba Cervera-Lierta, Elies Gil-Fuster, Jose I. Latorre (2020), "Data re-uploading for a universal quantum classifier", *Quantum* 4, 226, arXiv:1907.02085 (https://arxiv.org/abs/1907.02085)
  - Verification: Verified (abstract/summary via web search)

- **Fourier spectrum theory of data encoding in VQCs**: Proved that PQCs with Pauli/Hamiltonian data encoding implement partial Fourier series `f_theta(x) = sum_{omega in Omega} c_omega(theta) exp(i omega x)`, where repeating data-encoding layers expands the accessible frequency spectrum `Omega` and trainable gates control the Fourier coefficients `c_omega`. Directly explains why a 1-layer RY VQC has restricted frequency expressivity on `cos(x_0 - x_1) cos(x_2 - x_3)` compared to multi-layer data re-uploading.
  - Source: Maria Schuld, Ryan Sweke, Johannes Jakob Meyer (2021), "The effect of data encoding on the expressive power of variational quantum machine learning models", *Physical Review A* 103, 032430, arXiv:2008.08605 (https://arxiv.org/abs/2008.08605)
  - Verification: Verified (abstract/summary via web search)

- **Projected Quantum Kernels (PQK)**: Projects quantum states back to classical representations via local reduced density matrices (such as single-qubit Pauli expectations) before applying a classical kernel (e.g., RBF), mitigating exponential kernel concentration and improving practical generalization over global fidelity kernels.
  - Source: Hsin-Yuan Huang et al. (2021), "Power of data in quantum machine learning", *Nature Communications* 12, 2631, arXiv:2011.01938 (https://arxiv.org/abs/2011.01938)
  - Verification: Verified (abstract/summary via web search)

- **Exponential concentration in quantum kernels**: Proved that high expressivity, global measurements, high entanglement, and hardware noise cause quantum kernel entries to concentrate exponentially with qubit count, forcing an exponential number of shots to avoid collapsing to a trivial input-independent model.
  - Source: Supanut Thanasilp, Samson Wang, M. Cerezo, Zoe Holmes (2024), "Exponential concentration in quantum kernel methods", *Nature Communications* (2024), arXiv:2208.11060 (https://arxiv.org/abs/2208.11060)
  - Verification: Verified (abstract/summary via web search)

- **Noise-induced barren plateaus (NIBPs)**: Proved that local Pauli/depolarizing noise flattens VQC cost landscapes exponentially with circuit depth and qubit count, degrading gradient trainability regardless of initialization strategy.
  - Source: Samson Wang, Enrico Fontana, M. Cerezo, Kunal Sharma, Akira Sone, Lukasz Cincio, Patrick J. Coles (2021), "Noise-induced barren plateaus in variational quantum algorithms", *Nature Communications* 12, 6961, arXiv:2007.14384 (https://arxiv.org/abs/2007.14384)
  - Verification: Verified (abstract/summary via web search)

- **Finite-shot requirements for fidelity and projected quantum kernels**: Analyzed how finite-shot sampling induces spread and concentration effects in both fidelity and projected quantum kernels, degrading SVM decision boundaries when the shot budget is too low.
  - Source: Artur Miroszewski, Marco Fellous Asiani, Jakub Mielczarek, Bertrand Le Saux, Jakub Nalepa (2024), "In Search of Quantum Advantage: Estimating the Number of Shots in Quantum Kernel Methods", arXiv:2407.15776 (https://arxiv.org/abs/2407.15776)
  - Verification: Verified (abstract/summary via web search)

- **Depolarizing noise characterization for noisy quantum kernels**: Derived theoretical bounds showing how depolarizing noise and increasing circuit depth contract the kernel spectrum and push the optimal noisy hypothesis toward trivial predictions.
  - Source: Yabo Wang, Bo Qi, Xin Wang, Tongliang Liu, Daoyi Dong (2024), "Power Characterization of Noisy Quantum Kernels", arXiv:2401.17526 (https://arxiv.org/abs/2401.17526)
  - Verification: Verified (abstract/summary via web search)

---

### 4. Already-Reported Standard Variations

- **Quantum kernel bandwidth tuning (feature scaling)**: Scaling input angles by a tunable bandwidth hyperparameter `c` directly controls the kernel's inductive bias and underfitting/overfitting trade-off, mitigating exponential kernel decay as qubit count grows.
  - Source: Ruslan Shaydulin, Stefan M. Wild (2022), "Importance of Kernel Bandwidth in Quantum Machine Learning", *Physical Review A*, arXiv:2111.05451 (https://arxiv.org/abs/2111.05451)
  - Verification: Verified (abstract/summary via web search)

- **Spectral analysis of kernel bandwidth and generalization**: Analytically confirmed in the large-qubit limit that tuning quantum kernel bandwidth reshapes the kernel integral operator spectrum, transitioning models from non-generalizing to strong generalization on aligned targets.
  - Source: Abdulkadir Canatar, Evan Peters, Cengiz Pehlevan, Stefan M. Wild, Ruslan Shaydulin (2023), "Bandwidth Enables Generalization in Quantum Kernel Models", *TMLR* (2023), arXiv:2206.06686 (https://arxiv.org/abs/2206.06686)
  - Verification: Verified (abstract/summary via web search)

- **Trainable quantum embedding kernels via kernel-target alignment**: Optimizes variational parameters inside a quantum feature map by maximizing kernel-target alignment, while also analyzing finite-shot bounds and noise mitigation for NISQ hardware.
  - Source: Thomas Hubregtsen, David Wierichs, Elies Gil-Fuster, Peter-Jan H. S. Derks, Paul K. Faehrmann, Johannes Jakob Meyer (2022), "Training Quantum Embedding Kernels on Near-Term Quantum Computers", *Physical Review A* 106, 042431, arXiv:2105.02276 (https://arxiv.org/abs/2105.02276)
  - Verification: Verified (abstract/summary via web search)

- **Layer depth versus noise trade-off in data re-uploading**: Repeatedly stacking data re-uploading blocks increases the accessible Fourier degree (Schuld et al. 2021), but increases two-qubit gate count and circuit depth, amplifying depolarizing noise and shot-estimation variance (Wang et al. 2021; Thanasilp et al. 2024).
  - Verification: Verified via the cited works above

---

### Search Queries

1. `"Better than classical" "subtle art of benchmarking quantum machine learning" Bowles arXiv`
2. `Schuld Sweke Meyer "Effect of data encoding on the expressive power" Fourier arXiv`
3. `"Power of data in quantum machine learning" "projected quantum kernel" Huang arXiv`
4. `"classical surrogates for quantum learning models" Schreiber Eisert Meyer arXiv`
5. `"Data re-uploading for a universal quantum classifier" Perez-Salinas arXiv`
6. `"Classically Approximating Variational Quantum Machine Learning with Random Fourier Features" Landman arXiv`
7. `"Potential and limitations of random Fourier features for dequantizing quantum machine learning" Sweke arXiv`
8. `"Exponential concentration in quantum kernel methods" Thanasilp arXiv`
9. `"Noise-induced barren plateaus in variational quantum algorithms" Wang Cerezo arXiv`
10. `"Importance of kernel bandwidth in quantum machine learning" Shaydulin Wild arXiv`
11. `"Supervised learning with quantum-enhanced feature spaces" Havlicek Nature arXiv`
12. `"Better than classical" Bowles 2403.07059 datasets "hidden manifold" "two curves" accuracy MLP SVM`
13. `"Random Features for Large-Scale Kernel Machines" Rahimi Recht NeurIPS 2007`
14. `"The Inductive Bias of Quantum Kernels" Kubler Buchholz Scholkopf arXiv`
15. `"Does provable absence of barren plateaus imply classical simulability" Cerezo arXiv`
16. `"projected quantum kernel" depolarizing noise "finite shots" classification accuracy arXiv`
17. `"data re-uploading" depolarizing noise shots classification accuracy benchmark arXiv`
18. `"2407.15776" "Estimating the Number of Shots in Quantum Kernel Methods" authors arXiv`
19. `"2401.17526" "Power Characterization of Noisy Quantum Kernels" authors arXiv`
20. `"Bandwidth enables generalization in quantum kernel models" Canatar Peters arXiv`
21. `"Training Quantum Embedding Kernels on Near-Term Quantum Computers" Hubregtsen arXiv`
