import sys, time, threading
import numpy as np
sys.path.insert(0, "../../../../../src")
from spmv import diffuse as diffuse1, make_random_csr
from scipy.sparse._sparsetools import csr_matvec

def diffuse_l(indptr, indices, data, x0, alpha, steps, P):
    # main thread coordinates with per-worker go/done locks instead of a Barrier
    x0 = np.ascontiguousarray(x0, dtype=np.float64)
    n = len(indptr) - 1
    a = float(alpha); c = (1.0 - a) / a
    cuts = np.searchsorted(indptr, np.linspace(0, indptr[-1], P + 1)).tolist()
    cuts[0], cuts[-1] = 0, n
    bufs = [x0.copy(), np.empty(n)]
    go = [threading.Lock() for _ in range(P)]; done = [threading.Lock() for _ in range(P)]
    for l in go + done: l.acquire()
    def step(k, t):
        r0, r1 = cuts[k], cuts[k + 1]
        x, y = bufs[t % 2], bufs[(t + 1) % 2]
        yk = y[r0:r1]
        np.multiply(x0[r0:r1], c, out=yk)
        csr_matvec(r1 - r0, n, indptr[r0:r1 + 1], indices, data, x, yk)
        yk *= a
    def work(k):
        for t in range(steps):
            go[k].acquire(); step(k, t); done[k].release()
    th = [threading.Thread(target=work, args=(k,)) for k in range(1, P)]
    for t_ in th: t_.start()
    for t in range(steps):
        for k in range(1, P): go[k].release()
        step(0, t)
        for k in range(1, P): done[k].acquire()
    for t_ in th: t_.join()
    return bufs[steps % 2]

for n in (20000, 100000):
    A = make_random_csr(n, 12, seed=1)
    ref = diffuse1(*A, alpha=0.85, steps=10)
    res = {}
    for P in (2, 3, 4, 6):
        err = np.max(np.abs(diffuse_l(*A, 0.85, 10, P) - ref))
        ts = []
        for _ in range(50):
            t0 = time.perf_counter(); diffuse_l(*A, 0.85, 10, P); ts.append(time.perf_counter() - t0)
        res[P] = (np.median(ts) * 1e3, err)
    ts = []
    for _ in range(50):
        t0 = time.perf_counter(); diffuse1(*A, alpha=0.85, steps=10); ts.append(time.perf_counter() - t0)
    print(n, "base %.3f ms" % (np.median(ts) * 1e3), {P: "%.3f ms err=%.1e" % v for P, v in res.items()})
