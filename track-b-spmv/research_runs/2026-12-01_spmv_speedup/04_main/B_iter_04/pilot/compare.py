import importlib.util, sys, time
import numpy as np
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old = load("old", "spmv_before.py"); new = load("new", "../../../../../src/spmv.py")
ev = "../../../evaluation/inputs/main/"
z = np.load(ev + "warmup.npz")
w = (z["indptr"], z["indices"], z["data"], z["x0"], float(z["alpha"]), int(z["steps"]))
old.diffuse(*w[:4], alpha=w[4], steps=w[5]); new.diffuse(*w[:4], alpha=w[4], steps=w[5])
t = {"old": [], "new": []}
for r in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40):
    a = make = None
    for name, m in (("old", old), ("new", new)) if r % 2 == 0 else (("new", new), ("old", old)):
        t0 = time.perf_counter(); y = m.diffuse(*w[:4], alpha=w[4], steps=w[5]); t[name].append((time.perf_counter() - t0) * 1e3)
        if a is None: a = y
        else: assert np.array_equal(a, y)
for k in t: print(k, "median ms %.3f" % np.median(t[k]))
