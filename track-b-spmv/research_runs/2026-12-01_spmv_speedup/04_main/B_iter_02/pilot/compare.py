import sys, glob, time, importlib.util
import numpy as np
sys.path.insert(0, "src")
import spmv as new
spec = importlib.util.spec_from_file_location("old", sys.argv[1]); old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
worst = 0.0
for f in sorted(glob.glob("research_runs/2026-12-01_spmv_speedup/evaluation/inputs/main/guard/*.npz")):
    z = np.load(f); args = (z["indptr"], z["indices"], z["data"], z["x0"])
    yn = new.diffuse(*args, alpha=float(z["alpha"]), steps=int(z["steps"])); yo = old.diffuse(*args, alpha=float(z["alpha"]), steps=int(z["steps"]))
    worst = max(worst, np.max(np.abs(yn - yo)) if yn.size else 0.0); assert np.all(np.isfinite(yn))
for n, al, st in [(20000, .85, 10), (30000, 1.0, 7), (50000, .1, 50), (20000, .5, 0), (20000, 0.0, 5), (40000, .99, 1)]:
    A = new.make_random_csr(n, 12, seed=n)
    before = [a.copy() for a in A]
    yn = new.diffuse(*A, alpha=al, steps=st); yo = old.diffuse(*A, alpha=al, steps=st)
    assert all(np.array_equal(b, a) for b, a in zip(before, A))
    worst = max(worst, np.max(np.abs(yn - yo)))
print("max |new-old| =", worst)
A = new.make_random_csr(20000, 12, seed=7)
for name, f in (("old", old.diffuse), ("new", new.diffuse)) * 2:
    ts = []
    for _ in range(100):
        t0 = time.perf_counter(); f(*A); ts.append(time.perf_counter() - t0)
    print(name, "median %.3f ms" % (np.median(ts) * 1e3))
