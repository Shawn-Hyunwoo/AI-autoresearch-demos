Pilot: minimal smoke check (not a performance ranking)

| case | description | status | guard_pass | primary_metric | wall_time_sec |
|---|---|---|---|---|---|
| C1 | d=5000 거듭제곱 스펙트럼 행렬에서 ‖A‖_F/tr(A)는 c=2일  | ok | True | 0.6328 | 12.39 |
| C2 | c=2에서 Hutch++ < NA-Hutch++ < Hutchinson  | ok | True | 2.828e-06 | 12.39 |
| C3 | c=1.5에서도 전 구간에서 Hutch++ < NA-Hutch++ < H | ok | True | 4.503e-05 | 12.39 |
| C4 | c=1에서 작은 m에서는 세 방법이 비슷하고, m이 커질수록 Hutch+ | ok | True | 0.0002307 | 12.39 |
| C5 | c=0.5에서 Hutch++와 NA-Hutch++는 Hutchinson보 | ok | True | 0.3289 | 12.39 |
| C6 | 상대오차는 로그-로그 그래프에서 직선 형태로 m^-γ에 비례해 줄며, 본 | ok | True | -1.139 | 12.39 |
| C7 | 적응형 Hutch++가 비적응형 NA-Hutch++보다 일관되게 상대오차 | ok | True | 2.455 | 12.39 |
| C8 | c가 클수록 Hutch++(및 NA-Hutch++)의 Hutchinson | ok | True | 8657 | 12.39 |
