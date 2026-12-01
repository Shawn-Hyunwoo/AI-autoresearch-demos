Iteration 3 is ready for the controller. It adds the classical control that was still missing for D2_C, our best quantum result. D2_C places its entangling gates on exactly the qubit pairs the data generator couples, so it has built-in knowledge of the task. Iteration 2 showed that without this knowledge it falls from 0.94 to 0.71 at six qubits. The open question is whether D2_C's lead comes from the quantum circuit or only from that knowledge.

**What changed**
- `src/models/d2c_fwht_parity.py` takes an optional `twin` argument. With it, the script computes the same pair-informed features exactly, with no shots and no noise, and saves the result as a classical model. Without the argument the code path is unchanged, so the earlier D2_C numbers still stand.
- `04_main/A_iter_03/run.sh` runs 8 new cases:
  - `D2_C_twin` on main, `n6`, `n6_ntr120` and `n6_ntr60`.
  - `D2_C` on `n6_ntr120`, `n6_ntr60` and `n4_s256`. These have not been run before, so D2_C can be compared with D2_A, the classical Fourier surrogate, at small training sizes.
  - `D2_C_noisy` on `n4_s256_p01_noisy`.

**What I ran myself (seed 0, not scored):** a smoke test of 3 cases. Every case folder was written, the quantum cases have `resources.json`, and there were no errors. The notes are in `exploratory/`.

DISCOVERY: Iteration 2 confirmed the confound: without the built-in pairing, D2_C drops from 0.94 to 0.71 at n6, below its own exact twin (0.77) and far below the classical D2_A (0.99).
DISCOVERY: This iteration adds D2_C_twin, which computes D2_C's pair-informed features exactly by classical means, to test whether D2_C's remaining value is quantum or only the pairing prior. It also runs D2_C at n6 with 60 and 120 training samples to compare with D2_A, and at 256 shots with and without noise.
SUMMARY: The best quantum classifier only did well because it was told which qubit pairs matter, and without that hint it falls behind the classical models.
SUMMARY: This round gives a classical model exactly the same hint and the same features, computed exactly without a quantum circuit, to see whether anything quantum is left.
SUMMARY: The hinted quantum classifier is also tested with fewer training samples, fewer shots and noise, to find any setting where it beats the classical Fourier surrogate.
NEXT: continue
