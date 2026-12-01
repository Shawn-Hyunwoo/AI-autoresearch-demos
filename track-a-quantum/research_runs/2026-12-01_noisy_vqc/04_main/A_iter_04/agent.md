Iteration 4 is set up and passed a small test run. No model code changed. This round only adds a new run script with 13 cases.

**Why this comparison:** across the earlier rounds, D2_A (a classical model) beats every quantum model, with one exception: at 6 qubits with only 60 training samples it falls to 0.71. That is the only setting where a quantum method could still come out ahead. So far, though, only D2_C has been run there, and D2_C gets a built-in hint about which qubit pairs matter. This round fills that setting with the quantum methods that get no such hint:
- **6 qubits, few samples:** the projected quantum kernel at 60 and 120 training samples. The fidelity kernel at 6 qubits with 60 and with 200 samples (it had only been run at 4 qubits). D1_A at 60 samples. D1_A's exact classical twin at 60 and 120 samples.
- **4 qubits, 60 samples (no case had run here before):** D2_A, the tuned periodic RBF, the projected quantum kernel, D1_A, D2_C and D2_C's classical twin.

**Test run:** seed 0 only, 3 cases (periodic RBF and D2_C's twin at 4 qubits with 60 samples, the fidelity kernel at 6 qubits with 60 samples). Every case folder was written, the quantum case has `resources.json`, and the logs show no errors. This run is not scored. A note on it is in `04_main/A_iter_04/exploratory/`. The command itself ended with exit code 1, but that came from my log-reading `tail` after `run.sh` had finished; rereading the logs separately showed them empty.

**Left out:** the multi-layer data re-uploading VQC is still not run. In the pilot it took 61 s at 4 qubits and was undertrained (0.52), and it would not fit the 5-minute limit at 6 qubits. The final report should state that this baseline is missing.

DISCOVERY: Iteration 3 showed that D2_C's pairing advantage can be reproduced classically: its exact classical twin with the same pairing prior matches it at n6 (0.95 vs 0.94), at 120 samples (0.90 vs 0.91) and at 60 samples (0.81 vs 0.80).
DISCOVERY: This iteration adds no model code. It runs the prior-free quantum models (D1_A, projected and fidelity kernels) and their classical twins at small training sizes (n4_ntr60, n6_ntr60, n6_ntr120). This is the only region where the classical D2_A was weak (0.71 at n6_ntr60).
SUMMARY: So far every quantum classifier either loses to a classical model or only matches a classical copy that uses the same hint about which qubit pairs matter.
SUMMARY: The one place the best classical model struggles is very small training sets, so this round runs the quantum methods that get no such hint there, at 4 and 6 qubits.
SUMMARY: If none of them beats the classical models with few samples, the conclusion is that this task shows no quantum advantage.
NEXT: done
