Per-claim reproduction verdicts (Reproduced when both trend and order of magnitude match across all seeds)

| Claim | Location | Description | Paper Value | Repro Mean | Trend | Scale | Verdict |
|---|---|---|---|---|---|---|---|
| C1 | 6.1절 본문, 11쪽 | d=5000 거듭제곱 스펙트럼 행렬에서 ‖A‖_F/tr(A)는 c=2일 때 0.63, c=0.5일 때 0.0 | c=2: 0.63, c=0.5: 0.02 | 0.6325324310642669 | True | True | Reproduced |
| C2 | 그림 1(a), 12쪽 (c=2, 빠른 감쇠) | c=2에서 Hutch++ < NA-Hutch++ < Hutchinson 순으로 상대오차가 작고, m=1000 | m=1000: H 2e-2, NA 1.35e-5, H++ 4e-6 | 4.670916546613846e-06 | True | True | Reproduced (reduced scale) |
| C3 | 그림 1(b), 12쪽 (c=1.5, 중간 감쇠) | c=1.5에서도 전 구간에서 Hutch++ < NA-Hutch++ < Hutchinson이고 m=1000에서 | m=1000: H 1.2e-2, NA 1.2e-4, H++ 4.5e-5 | 5.564871664931481e-05 | True | True | Reproduced |
| C4 | 그림 1(c), 12쪽 (c=1, 느린 감쇠) | c=1에서 작은 m에서는 세 방법이 비슷하고, m이 커질수록 Hutch++는 Hutchinson보다 약 1자 | m=1000: H 4e-3, NA 7e-4, H++ 3e-4 | 0.0002924062778737673 | True | True | Reproduced |
| C5 | 그림 1(d), 12쪽 (c=0.5, 매우 느린 감쇠) | c=0.5에서 Hutch++와 NA-Hutch++는 Hutchinson보다 본질적으로 나쁘지 않으며, 작은  | m=1000: H 4.75e-4, NA 7.75e-4, H++ 3.75e-4 | 0.7669198766314099 | False | True | Not reproduced |
| C6 | 6.1절 본문, 11쪽; 그림 1(a)~(d), 12쪽 | 상대오차는 로그-로그 그래프에서 직선 형태로 m^-γ에 비례해 줄며, 본문 기대 상계는 Hutchinson  | Hutch++ 기울기 c=2,1.5,1,0.5: -1.9,-1.4,-1.0,-0.7; Hutchinson 약 -0.475 | -1.0395392756685853 | True | True | Reproduced (reduced scale) |
| C7 | 6.1절 본문 11쪽('consistently bett | 적응형 Hutch++가 비적응형 NA-Hutch++보다 일관되게 상대오차가 작다 | NA/Hutch++ 비 약 1.5~3배 | 2.2414783011688426 | True | True | Reproduced |
| C8 | 6.1절 본문 11쪽(Lemma 2 서술, 스펙트럼 민 | c가 클수록 Hutch++(및 NA-Hutch++)의 Hutchinson 대비 이득이 커지고, Hutchin | m=1000 Hutchinson/Hutch++ 비 c=2,1.5,1,0.5: 5e3,2.5e2,13,1.3 | 4505.608770996074 | True | True | Reproduced (reduced scale) |
