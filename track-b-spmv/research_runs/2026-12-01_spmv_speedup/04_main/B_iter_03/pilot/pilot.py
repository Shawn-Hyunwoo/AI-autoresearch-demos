# D1_C pilot: current step (c*x0 init, matvec, *=a) vs D1_C step (fill 0, matvec, *=a, +=c0)
import sys, time
import numpy as np
sys.path.insert(0, "src"); sys.path.insert(0, sys.argv[1])
import spmv as cur
import b0_spmv as b0
from scipy.sparse._sparsetools import csr_matvec

def d1c(indptr, indices, data, x0, alpha, steps):
    n = len(indptr) - 1
    x0 = np.ascontiguousarray(x0, dtype=np.float64)
    if steps <= 0: return x0.copy()
    c0 = (1.0 - alpha) * x0
    bufs = [x0.copy(), np.empty(n)]
    for t in range(steps):
        y = bufs[(t + 1) % 2]; y.fill(0)
        csr_matvec(n, n, indptr, indices, data, bufs[t % 2], y)
        np.multiply(y, alpha, out=y); np.add(y, c0, out=y)
    return bufs[steps % 2]

# accuracy vs pure-python B0
for n, deg, a, s in [(64, 8, .85, 10), (1000, 12, .5, 25), (500, 4, .1, 50), (400, 1, .99, 30), (200, 6, 1.0, 10), (200, 6, 0.0, 10)]:
    ip, ix, d, x0 = cur.make_random_csr(n, deg, seed=7)
    ref = b0.diffuse(ip, ix, d, x0, alpha=a, steps=s)
    e_cur = np.max(np.abs(cur.diffuse(ip, ix, d, x0, alpha=a, steps=s) - ref))
    e_d1c = np.max(np.abs(d1c(ip, ix, d, x0, a, s) - ref))
    print(f"n={n} a={a} s={s}: err_current={e_cur:.2e} err_d1c={e_d1c:.2e}")

# speed, single thread both (isolates the per-step vector passes), then current parallel
ip, ix, d, x0 = cur.make_random_csr(20000, 12, seed=1)
def cur1(ip, ix, d, x0, a, s):
    n = len(ip) - 1; c = (1 - a) / a; bufs = [x0.copy(), np.empty(n)]
    for t in range(s):
        y = bufs[(t + 1) % 2]; np.multiply(x0, c, out=y)
        csr_matvec(n, n, ip, ix, d, bufs[t % 2], y); y *= a
    return bufs[s % 2]
T = {"cur_1thread": [], "d1c_1thread": [], "cur_parallel": []}
for _ in range(30):
    for k, f in [("cur_1thread", lambda: cur1(ip, ix, d, x0, .85, 10)), ("d1c_1thread", lambda: d1c(ip, ix, d, x0, .85, 10)),
                 ("cur_parallel", lambda: cur.diffuse(ip, ix, d, x0, alpha=.85, steps=10))]:
        t0 = time.perf_counter(); f(); T[k].append((time.perf_counter() - t0) * 1e3)
for k, v in T.items(): print(k, f"median {np.median(v):.3f} ms")
