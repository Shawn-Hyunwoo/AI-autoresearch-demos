# new (D1_C in parallel diffuse) vs previous best, interleaved; error vs pure-python reference
import sys, time
import numpy as np
sys.path.insert(0, "src"); sys.path.insert(0, sys.argv[1])
import spmv as new, head_spmv as old, b0_spmv as b0
for n, deg, a, s in [(64, 8, .85, 10), (1000, 12, .5, 25), (500, 4, .1, 50), (400, 1, .99, 30), (200, 6, 1.0, 10), (200, 6, 0.0, 10), (200, 6, .85, 0)]:
    ip, ix, d, x0 = new.make_random_csr(n, deg, seed=7)
    ref = b0.diffuse(ip, ix, d, x0, alpha=a, steps=s)
    print(f"n={n} a={a} s={s}: err_new={np.max(np.abs(new.diffuse(ip, ix, d, x0, alpha=a, steps=s) - ref)):.1e} "
          f"err_old={np.max(np.abs(old.diffuse(ip, ix, d, x0, alpha=a, steps=s) - ref)):.1e}")
ip, ix, d, x0 = new.make_random_csr(20000, 12, seed=1)
ref = b0.diffuse(ip, ix, d, x0, alpha=.85, steps=10)
print("n=20000 err_new", np.max(np.abs(new.diffuse(ip, ix, d, x0, alpha=.85, steps=10) - ref)))
T = {"old": [], "new": []}
for _ in range(50):
    for k, m in [("old", old), ("new", new)]:
        t0 = time.perf_counter(); m.diffuse(ip, ix, d, x0, alpha=.85, steps=10); T[k].append((time.perf_counter() - t0) * 1e3)
for k, v in T.items(): print(k, f"median {np.median(v):.3f} ms")
