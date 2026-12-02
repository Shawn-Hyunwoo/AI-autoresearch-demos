# repo_scan (claude/sonnet/medium)

## 규칙

규칙 문서는 저장소 안에 없습니다. `CLAUDE.md`와 `AGENTS.md`는 저장소에 없고, 추적 파일은 `.gitignore`, `README.md`, `src/trace_baseline.py` 3개뿐입니다. 아래는 `README.md`, `.gitignore`, `research_runs/2026-12-01_hutchpp_repro/00_spec.md`(계획서 사본), 전역 `~/.claude/CLAUDE.md`, 지시문에서 가져왔습니다. 지시문에 `~/.claude/CLAUDE.md`가 이미 실려 있어서 따로 읽지는 않았습니다.

- **실행 환경**
  - `research_runs/2026-12-01_hutchpp_repro/00_spec.md`: 계획서의 `base_env`는 `TTA`이고, `numpy`와 `scipy`만 쓰기로 되어 있습니다.
  - `research_runs/2026-12-01_hutchpp_repro/env.txt`: 실제 실행 환경의 pip freeze입니다. Python 3.11.15, numpy 2.4.6, scipy 1.17.1이고, torch 2.11.0+rocm7.2도 들어 있습니다.
  - 지시문 안전 수칙 5번: 패키지 설치와 제거는 활성 venv(`.../2026-12-01_hutchpp_repro/venv`)에서만 합니다.
  - 전역 CLAUDE.md: 수 분을 넘는 실행은 크기, 반복 횟수, 예상 시간을 제시하고 승인을 받아야 합니다. smoke 테스트는 수십 초 안에 끝나야 합니다.
  - 계획서 예산: `run_timeout_min: 5`, `seeds: 3`, `max_iterations: 3`.
- **금지 사항**
  - `.gitignore`, `README.md`: `papers/*.pdf`는 커밋하지 않습니다. `.autoresearch/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`도 무시 대상입니다.
  - 지시문 안전 수칙 2번: git은 `log`, `show`, `diff`, `status`만 씁니다. 커밋, 브랜치, push는 제어기가 합니다.
  - 지시문 안전 수칙 8번: 정답 파일을 찾거나 읽지 않고, 결과를 정답에 맞추는 코드도 쓰지 않습니다.
  - 전역 CLAUDE.md: 기존 `results_on_*/` 파일은 덮어쓰지 않습니다. 데이터 생산 작업은 결과가 예상과 달라도 설정을 바꿔 재시도하지 않고 그대로 저장하고 보고합니다.
- **결과 기록 형식**
  - 지시문 안전 수칙 3번: 새 출력과 로그는 `research_runs/2026-12-01_hutchpp_repro/` 아래 지정된 폴더에만 씁니다.
  - `research_runs/2026-12-01_hutchpp_repro/00_spec.md`: 평가 지표는 claim별 `trend_ok`(경향 일치)와 `scale_ok`(자릿수 일치)입니다. guard는 모든 claim의 상대 오차가 같은 matvec(행렬-벡터 곱) 예산 m에서 계산된 유한한 float64 값이어야 한다는 것입니다.
  - 같은 파일: `d=5000` 직교행렬 생성이 너무 느리면 직교 불변성을 투명하게 쓰거나, 줄인 차원을 `reduced.txt`에 적습니다.
  - 전역 CLAUDE.md: 보고에 쓰는 수치는 방금 생성된 결과 파일을 다시 읽고 경로와 키를 인용합니다. 한국어로 쓰고, 이모지는 쓰지 않습니다.
- **코드 스타일**
  - 전역 CLAUDE.md: 스크립트는 문제 정의, 회로나 알고리즘, 기댓값, 결과 저장 순서로 위에서 아래로 읽히게 씁니다.
  - 같은 파일: 공용 함수는 `common.py` 하나에만 둡니다. dataclass, 레지스트리, 데코레이터, 클래스 계층, argparse 하위 명령은 금지입니다. 값은 스크립트 상단 변수로 두고, 크기와 반복 횟수는 `sys.argv`로 받습니다.
  - 같은 파일: 시간은 `time.perf_counter()`로 인라인 측정합니다. 주석은 한두 줄이고, 결과는 `results_on_<TAG>/<실험명>/`에 쓰며, 스크립트는 `python bench/<이름>.py`로 단독 실행됩니다.
  - 이 저장소에는 `bench/`와 `results_on_*/` 구조가 아직 없습니다.

## 재사용 자산

재사용할 수 있는 코드는 `src/trace_baseline.py` 하나입니다.

- `src/trace_baseline.py:8`, `power_law_eigenvalues(dim, c)`: 대각 스펙트럼 `Lambda_ii = i^{-c}`를 float64로 돌려줍니다. 계획서의 `c ∈ {2, 1.5, 1, 0.5}`에 그대로 쓸 수 있습니다.
- `src/trace_baseline.py:14`, `hutchinson_trace(matvec, dim, queries, seed)`: Rademacher 프로브를 쓰는 Hutchinson 추정기입니다. `matvec`는 `(dim, queries)` 행렬을 한 번에 받아야 하고, 쿼리 수가 `queries`입니다.
- 없는 것:
  - Hutch++와 NA-Hutch++ 구현: 둘 다 없습니다.
  - 무작위 직교행렬 `Q` 생성과 `A = Q Λ Q^T` 구성: 없습니다.
  - 상대 오차 계산과 `trend_ok`, `scale_ok` 판정: 없습니다.
  - 결과 저장용 `common.py`: 없습니다.
  - 데이터 로더와 실험 스크립트: 없습니다.
- `.gitignore`: `papers/*.pdf`는 이미 제외돼 있습니다.
- 논문 PDF `papers/hutchpp_2010.09649.pdf`는 현재 저장소에 없습니다(`papers/` 디렉터리가 없음). 논문 읽기 단계에서 제어기가 넣어 줘야 합니다.

## 관련 과거 결과

없습니다.

- git 이력은 `2226f5b Initial baseline for toy_hutchpp_repro` 한 커밋뿐이고, 추가한 파일은 위 3개입니다.
- `results_on_*/`, `bench/`, 노트, 로그가 모두 없습니다.
- `research_runs/2026-12-01_hutchpp_repro/`에는 이번 실행의 제어 파일만 있습니다.
  - `00_spec.md`: 계획서 사본입니다.
  - `env.txt`: 환경 스냅샷입니다.
  - `providers.yaml`: 제어기의 모델 호출 설정입니다. 첫 줄 주석이 "toy_spmv Track B 실행용 사본"이라서, 이 연구용이 아니라 다른 실행에서 복사된 파일로 보입니다. 이 연구에 영향이 있는지는 확인하지 못했습니다.

이 저장소에는 따라 할 선행 구현이나 과거 수치가 없으므로, Hutch++ 계열과 평가 코드는 새로 작성해야 합니다.
