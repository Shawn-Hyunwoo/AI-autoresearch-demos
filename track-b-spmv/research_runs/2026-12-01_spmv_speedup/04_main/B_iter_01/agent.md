I rewrote the two slow functions on top of SciPy's built-in sparse kernel. On my run of the benchmark the median diffusion time dropped from 466.79 ms (current best) to 2.71 ms. The only code change is in `src/spmv.py`, and the accuracy checks all pass.

**What changed.** `spmv` now passes the original arrays straight to SciPy's compiled sparse multiply. It still adds up each row in the same order as before. `diffuse` keeps the matrix as it is and does each step in place on two reused buffers: fill with ((1−α)/α)·x₀, add A·x, then multiply by α. α=0 and steps=0 return a copy of x₀. If `indptr` and `indices` have different integer types, they are converted to the same type.

**Why I didn't ship the assigned method as written.** The assigned candidate rescales the state each step so the final α multiply happens only once. I timed it against two comparison methods on two speed inputs (n=20000, 10 steps, 30 repeats each). Log: `04_main/B_iter_01/pilot/variants_seed1000.log`, `variants_seed1001.log`.

| Method | ms (seed1000) | ms (seed1001) |
|---|---|---|
| Pre-scale the matrix by α (comparison method) | 2.623 | 2.617 |
| Simple no-copy (what I shipped) | 2.579 | 2.502 |
| Assigned rescaling method | 2.538 | 2.487 |

The rescaling method is only about 1% faster than the simple no-copy version. It also needs extra code to stop numbers overflowing when α is small. Its own drop rule says to discard it if it adds complexity with no real gain over the simple version, so I shipped the simple version.

**Checks** (log: `pilot/guard_check.log`):
- I compared against the original pure-Python code on all 9 accuracy-check inputs. The largest diffusion error is 2.78e-17 (limit 1e-12), and `spmv` matches exactly.
- All outputs are finite float64, and the input arrays are not modified.
- `tests/test_spmv.py` prints OK.

I also ran `run_bench.sh` once into `pilot/smoke_bench`. It printed "median ms = 2.7086" and took about 0.8 s. The scored measurement is still the controller's.

I wrote only under `04_main/B_iter_01/pilot/` and did not commit anything.

DISCOVERY: Replaced the pure-Python double loop with SciPy's compiled CSR kernel, passing the original arrays with no copy and keeping the same row summation order, which makes it about 170x faster (466.79 → 2.71 ms in the smoke run). The assigned rescaling method was only about 1% faster than the simple no-copy version and needs overflow handling, so by its own drop rule I shipped the simple version.
SUMMARY: Rewrote the sparse matrix–vector product and the diffusion loop to use SciPy's compiled sparse kernel instead of pure-Python loops.
SUMMARY: In one run of the benchmark script, the median diffusion time on the 20000-node speed set went from 466.79 ms (current best) to 2.71 ms.
SUMMARY: On all 9 accuracy-check inputs, the largest error against the original code is 2.78e-17 (limit 1e-12), with no NaN/Inf, inputs unchanged, and the repo test passing.
SUMMARY: The assigned rescaling method was only about 1% faster than the simpler version and needs overflow handling, so I shipped the simpler version.
NEXT: continue
