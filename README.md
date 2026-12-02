# AI-autoresearch-demos

Public end-to-end demo runs produced by [AI-autoresearch](https://github.com/Shawn-Hyunwoo/AI-autoresearch).

Each folder on `main` holds an intentionally simple starting baseline. Each completed run lives on its own `autoresearch/<track>` branch so you can inspect the exact diff against `main`, every controller-scored `results.tsv` and `score.json`, rival-vendor audits (`05_audit.md`, `05_audit/fatal.json`), and the final verified report (`06_report.md`).

> Note: Large regenerable binary array dumps (`*.npz`) and paper PDF/extracted full-text files are omitted from this public demo repository to keep clone size light and respect paper licenses. Every source file, evaluation script (`prepare.py`, `metrics.py`, `run_bench.sh`, `test_gate.py`), lock manifest (`lock.json`), score record, audit, and report is preserved verbatim.

## Demo Runs

| Track | Folder (`main`) | Result Branch | Status | Headline Result | Diff |
|---|---|---|---|---|---|
| Track B: Code Optimization | `track-b-spmv/` | [`autoresearch/track-b-spmv`](../../tree/autoresearch/track-b-spmv) | Completed | `462.456 ms` -> `1.531 ms` (`99.669%` faster, ~302x); rival auditor caught an extreme-`alpha` overflow edge case and report narrowed scope honestly | [Compare](../../compare/main...autoresearch/track-b-spmv) |
| Track A: General (Monte Carlo) | `track-a-general/` | [`autoresearch/track-a-general`](../../tree/autoresearch/track-a-general) | Completed | 78/78 unseen final cases passed, 0 fatal audits; scrambled Sobol' + OLS control variate (`BASE_6_RQMC`) led 6/7 regimes (`0.00754` vs plain MC `0.977` in `main`), `BASE_3_sobol` led `osc_phase` (`0.154`), and both new proposals were cleanly falsified; checker auto-fixed 6 numeric slips | [Compare](../../compare/main...autoresearch/track-a-general) |
| Track A: Quantum (+resources, noise) | `track-a-quantum/` | [`autoresearch/track-a-quantum`](../../tree/autoresearch/track-a-quantum) | Completed | Unseen final holdout (`n=6`, 200 train): classical group-sparse Fourier `D2_A` `0.970` vs prior-free quantum `0.680` to `0.757`; rival audits caught 3 fatal flaws (shot double-counting, invalid bound, pairing prior) and retracted false advantage claims | [Compare](../../compare/main...autoresearch/track-a-quantum) |
| Track C: Theorem & Refutation | `track-c-theorem/` | [`autoresearch/track-c-theorem`](../../tree/autoresearch/track-c-theorem) | Completed | Proved exact closed-form finite-`n` upper/lower bounds (`B_n`, `B_n_low`) tightening Bai-Golub `B_v`; Round 1 caught 2 flaws, Round 2 passed (`logic_sound: true`, `0` counterexamples across 266+833 4-category probes), 0 fatal audits, checker auto-fixed 4 factual details | [Compare](../../compare/main...autoresearch/track-c-theorem) |
| Track D: Paper Reproduction | `track-d-repro/` | [`autoresearch/track-d-repro`](../../tree/autoresearch/track-d-repro) | Completed | Hutch++ (`arXiv:2010.09649`) claims C1-C8: 8/8 guard pass, 7/8 reproduced (4 full-scale, 3 reduced-scale), C5 not reproduced with targeted author questions (`NA/H` 3.13x-3.44x > 3x on seed 1); rival auditor caught 2 fatal mid-budget exceptions (C4 at `m=24`, C8 at `m=48`) and report scoped both honestly; checker auto-fixed 2 items | [Compare](../../compare/main...autoresearch/track-d-repro) |

---

## 한국어 안내

[AI-autoresearch](https://github.com/Shawn-Hyunwoo/AI-autoresearch)로 실제 모델을 끝까지 돌려 생성한 공개 데모 실행 기록 모음입니다.

- `main` 브랜치에는 각 트랙의 단순한 출발 코드가 폴더별로 들어 있습니다.
- 실행이 끝난 결과는 `autoresearch/<track>` 브랜치에 커밋 하나로 남깁니다. 위 표의 `Compare` 링크를 누르면 원본 코드에서 무엇이 어떻게 바뀌었는지, `results.tsv`, 최종 확인 표, 타사 모델 감사 지적(`05_audit.md`, `fatal.json`), 최종 보고서(`06_report.md`)를 바로 확인할 수 있습니다.
- 저장소 용량을 가볍게 유지하고 논문 라이선스를 존중하기 위해 재생성 가능한 `.npz` 바이너리 결과 배열과 논문 PDF 및 추출 원문 텍스트만 제외했고, 모든 소스 코드, 평가 스크립트, 점수 JSON, 감사 기록, 보고서는 원문 그대로 보관했습니다.

## Links

- Interactive showcase: [shawn-hyunwoo.github.io/AI-autoresearch](https://shawn-hyunwoo.github.io/AI-autoresearch/)
- Tool repository: [Shawn-Hyunwoo/AI-autoresearch](https://github.com/Shawn-Hyunwoo/AI-autoresearch)
- License: MIT
