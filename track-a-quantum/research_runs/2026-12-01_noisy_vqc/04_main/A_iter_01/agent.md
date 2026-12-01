I wrote `04_main/A_iter_01/run.sh` and made no code changes. It reuses the pilot model scripts in `src/models/` and runs 41 cases, 6 at a time.

- **What it checks first:** the kill_if comparison for each of the three selected candidates, against classical baselines and controls that were tuned the same way.
  - **D1_A vs D1_A_local:** Bell-basis readout against its local-readout control at matched shots, on the main input (1024 shots), the 256-shot input, n6, and the noisy inputs.
  - **D2_C vs D2_C_xy:** the Walsh-Hadamard classifier against its unentangled X/Y-readout control in exact simulation, at n6 and with noise. The `BASE_3@n6` case is the classical comparison for the noise kill rule.
  - **D2_A at n6:** compared with `BASE_3` and `BASE_4` at 60, 120 and 200 training samples.
- **Classical twins included:** the exact twin of D1_A (`D1_A_twin`) and the Fourier ridge (`BASE_4`), which covers D2_C's feature span.
- **Left out on purpose:**
  - **BASE_6 (2-layer re-uploading VQC):** it takes about 61 s at n4, about 40 min projected at n6, and it is undertrained (pilot accuracy 0.52). It needs its own tuned version in a later iteration.
  - **D2_C's built-in pair layout:** D2_C still uses the qubit pairs that the data generator couples, which is prior knowledge of the task. A version without that is not built yet.
- **What I ran myself, with `AR_SEED=0` and not scored:**
  - A smoke test on `BASE_1@main` produced the case folder with `predictions.json`.
  - A timing check of the 5 heaviest n6 cases took 30 s in total. The slowest was `D1_A_local@n6`, at about 30 s.
  - Both are in `04_main/A_iter_01/exploratory/`.

DISCOVERY: Iteration 1 changes no model code. It runs a kill_if panel: D1_A vs its matched-shot local-readout control (D1_A_local) at 256 and 1024 shots, at n4 and n6, and under noise. D2_C vs its unentangled X/Y control in exact simulation, and vs the tuned periodic RBF at n4/n6 with p=0.01. D2_A vs the periodic RBF and Fourier ridge at d=6 with 60, 120 and 200 training samples.
DISCOVERY: Classical twins are included (the exact D1_A twin and the full integer-frequency Fourier ridge). BASE_6 is left out because it would exceed the 5-minute limit at n6 and was undertrained in the pilot. D2_C's built-in knowledge of which qubit pairs interact is still uncorrected.
SUMMARY: This round tests whether each of the three selected ideas fails its own pre-registered kill test.
SUMMARY: For the Bell-pair readout, the question is whether measuring qubit pairs together beats measuring them separately with the same number of shots.
SUMMARY: For the parity-correlator classifier, the question is whether the entangling gates matter compared with a fair unentangled version, and whether it holds up against a tuned classical kernel under noise.
SUMMARY: For the classical Fourier surrogate, the question is whether it clearly beats simpler tuned classical models at six qubits with little data. Exact classical copies of the quantum features are included, so any quantum gain can be checked against them.
NEXT: continue
