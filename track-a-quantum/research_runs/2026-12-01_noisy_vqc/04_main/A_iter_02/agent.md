Iteration 2 is ready for the controller. It tests the biggest problem left from iteration 1: D2_C, the best quantum result, puts its entangling gates on exactly the qubit pairs the data generator couples. That is built-in knowledge of the task, so it may explain D2_C's lead over the classical baselines.

**What I added**
- A new script, `src/models/d2c_all_matchings.py`. It runs the same D2_C circuit once for every way of splitting the qubits into pairs (3 ways at 4 qubits, 15 at 6). The total shot budget is divided evenly across them, as D1_A already does. This removes the built-in pair knowledge.
- With the extra argument `twin`, the same script computes the same features exactly, with no shots and no noise. This is the classical twin control.
- `04_main/A_iter_02/run.sh` runs 11 new cases:
  - `D2_C_all` on the main input, `n4_s256`, `n6`, `n6_ntr120` and `n6_ntr60`. The 6-qubit sample-size inputs allow a comparison with D2_A, the classical Fourier surrogate.
  - `D2_C_all_twin` on main and `n6`.
  - `D2_C_all_noisy` on the three 1% noise inputs.
  - `D1_A@n6_ntr120`, so the two pairing-free quantum methods can be compared at small sample size.
- I left `d2c_fwht_parity.py` unchanged, so the existing D2_C numbers stay valid.

**What I ran myself (seed 0, not scored)**
- A smoke test on four cases wrote every case folder and `resources.json`. The slowest case, the 6-qubit noisy one, took about 15 s.
- The first smoke run showed a bug in my own `run.sh`: a trailing space joined lines, so `D2_C_all_twin` was silently skipped. I fixed it, and on re-running the case folder was created.
- Notes are in `04_main/A_iter_02/exploratory/`.

**Still open:** the tuned 2-layer re-uploading VQC (BASE_6) has not been run. It is too slow at 6 qubits under the 5-minute limit.

DISCOVERY: D2_C's lead (0.94 at n6 against 0.63 for the periodic RBF and 0.66 for the Fourier ridge) may come from its entangling gates being placed on exactly the generator's coupled qubit pairs. This iteration adds D2_C_all, which runs the same circuit over all perfect matchings with the shots split, plus its exact classical twin D2_C_all_twin.
DISCOVERY: Iteration 1 kill tests passed: D1_A beat its local-readout control by 8.7 pp at 256 shots and 5 pp at 1024. D2_C beat its unentangled X/Y control by 23 pp in exact simulation and the periodic RBF by over 30 pp at p=0.01. D2_A (0.99 at n6) beats every quantum candidate. The D2_C pass is still confounded by the built-in pairing.
SUMMARY: The best quantum classifier so far was given the answer to which qubit pairs matter, because its entangling gates sit on exactly the pairs the data generator links.
SUMMARY: This round removes that hint by running the circuit over every possible pairing, with the same total number of shots shared among them.
SUMMARY: An exact, noise-free classical copy of the same features runs alongside it, to see whether any remaining advantage is quantum or just a good feature set.
SUMMARY: The pairing-free version is also tested with fewer training samples, at six qubits, and with noise, so it can be compared with the classical Fourier surrogate and the Bell-pair readout under the same conditions.
NEXT: continue
