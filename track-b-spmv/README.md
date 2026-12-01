# toy_spmv

Small benchmark repository for Track B optimization demos.

Implements damped sparse graph diffusion (`x_{t+1} = (1 - alpha) * x0 + alpha * (A @ x_t)`) over a CSR sparse matrix in `src/spmv.py`. The starting implementation uses plain Python loops intentionally so optimization passes have clear headroom while preserving `float64` accuracy within `1e-12`.
