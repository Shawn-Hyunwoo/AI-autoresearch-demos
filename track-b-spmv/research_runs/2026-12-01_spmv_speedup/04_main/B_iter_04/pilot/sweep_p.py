import sys, time
import numpy as np
sys.path.insert(0, "../../../../../src")
import spmv as S
z = np.load("../../../evaluation/inputs/main/warmup.npz")
args = (z["indptr"], z["indices"], z["data"], z["x0"])
alpha, steps = float(z["alpha"]), int(z["steps"])
print("n", len(args[0]) - 1, "nnz", args[0][-1], "steps", steps)
Ps = [int(p) for p in sys.argv[1:]] or [1, 2, 4, 6, 8, 12]
ref = None
times = {p: [] for p in Ps}
for r in range(40):
    for p in Ps:
        S._PAR_THREADS = p
        t0 = time.perf_counter(); y = S.diffuse(*args, alpha=alpha, steps=steps); times[p].append((time.perf_counter() - t0) * 1e3)
        ref = y if ref is None else ref
        assert np.array_equal(y, ref)
for p in Ps:
    print(p, "median ms %.3f" % np.median(times[p]))
