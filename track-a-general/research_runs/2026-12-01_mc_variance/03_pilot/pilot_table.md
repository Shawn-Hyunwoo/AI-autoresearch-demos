파일럿: 최소 규모 동작 확인 (성능 순위가 아님)

| case | 무엇인가 | status | guard_pass | primary_metric | wall_time_sec |
|---|---|---|---|---|---|
| BASE_1 | Plain i.i.d. Monte Carlo (plain_mc_integ | ok | True | 1.003 | 0.4324 |
| BASE_2 | Scrambled Sobol' RQMC (scipy.stats.qmc.S | ok | True | 0.01412 | 0.7078 |
| BASE_3 | Global Antithetic Variates (even-budget  | ok | True | 0.6446 | 0.5776 |
| BASE_4 | Latin Hypercube Sampling (scipy.stats.qm | ok | True | 0.1264 | 1.108 |
| BASE_5 | Scrambled Halton RQMC (scipy.stats.qmc.H | ok | True | 0.09479 | 2.811 |
| BASE_6 | Pointwise-OLS Control Variates (MC and R | ok | True | 0.05836 | 6.469 |
| CTRL_D1_B |  | ok | True | 1.333 | 0.4087 |
| CTRL_D2_A |  | ok | True | 0.01578 | 10.14 |
| D1_B | Antithetic orbits coded by Reed-Muller c | ok | True | 1.107 | 0.6478 |
| D2_A | Two-Scale Cross-Fitted OMP Control Varia | ok | True | 0.04728 | 18.89 |
