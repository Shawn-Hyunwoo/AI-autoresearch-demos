import sys, time, numpy as np
from scipy.sparse import _sparsetools as st
z = np.load(sys.argv[1]); ip, ix, d, x0, a, S = z["indptr"], z["indices"], z["data"], z["x0"], float(z["alpha"]), int(z["steps"])
n = len(x0)

def known2(ip, ix, d, x0, a, S):  # alpha*data prescale + copyto
    ad = a * d; x = x0.copy(); y = np.empty(n); c0 = (1 - a) * x0
    for _ in range(S):
        np.copyto(y, c0); st.csr_matvec(n, n, ip, ix, ad, x, y); x, y = y, x
    return x

def simple(ip, ix, d, x0, a, S):  # y=((1-a)/a)x0; y+=Ax; y*=a
    c = (1 - a) / a; x = x0.copy(); y = np.empty(n)
    for _ in range(S):
        np.multiply(x0, c, out=y); st.csr_matvec(n, n, ip, ix, d, x, y); y *= a; x, y = y, x
    return x

def gauge(ip, ix, d, x0, a, S):  # z_{t+1} = c_t x0 + A z_t, x_S = a^S z_S
    x = x0.copy(); y = np.empty(n)
    for t in range(S):
        np.multiply(x0, (1 - a) * a ** -(t + 1), out=y); st.csr_matvec(n, n, ip, ix, d, x, y); x, y = y, x
    x *= a ** S
    return x

def d1c(ip, ix, d, x0, a, S):  # y=0; y+=Ax; y*=a; y+=c0 (B0 op order)
    c0 = (1 - a) * x0; x = x0.copy(); y = np.empty(n)
    for _ in range(S):
        y.fill(0); st.csr_matvec(n, n, ip, ix, d, x, y); y *= a; y += c0; x, y = y, x
    return x

fs = dict(known2=known2, simple=simple, gauge=gauge, d1c=d1c)
ref = d1c(ip, ix, d, x0, a, S)
ts = {k: [] for k in fs}
for r in range(30):
    for k, f in fs.items():
        t0 = time.perf_counter(); out = f(ip, ix, d, x0, a, S); ts[k].append((time.perf_counter() - t0) * 1e3)
for k in fs:
    print(k, "median_ms=%.4f" % np.median(ts[k]), "maxdiff_vs_d1c=%.2e" % np.max(np.abs(fs[k](ip, ix, d, x0, a, S) - ref)))
