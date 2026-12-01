## 규칙

저장소 안에는 `CLAUDE.md`, `AGENTS.md`가 없다. 적용 규칙의 출처는 아래와 같다.

실행 환경
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: CPU에서만 실행하고, `TTA` 환경에 설치된 `numpy`, `scipy`만 쓰며 추가 설치는 하지 않는다.
- `research_runs/2026-12-01_spmv_speedup/env.txt`: Python 3.11.15, `numpy==2.4.6`, `scipy==1.17.1`, base commit `cfa16a4`. 목록에 `pytest`와 `numba`가 없다. venv를 직접 실행해 확인하지는 않았다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: 반복 최대 4회, crash 수리 2회, `bench_rounds: 3`, 실행 제한 3분이다. `timing_rule: "single"`의 정의는 저장소에 없다.

평가 계약과 금지 사항
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: guard는 순수 파이썬 float64 기준 출력 대비 `max_abs_err <= 1e-12`, NaN/Inf 없음, `tests/test_spmv.py` 통과다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: metric은 `diffuse` 실행 시간 중앙값(ms, 예시 n=20000, avg_degree=12, steps=10)이다. 낮을수록 좋고 최소 개선폭은 2.0%다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: `spmv`, `diffuse`의 시그니처와 `float64` `np.ndarray` 반환을 유지한다. 결과 캐싱, `float32` 강등, 스텝 조기 중단은 금지다.
- `research_runs/2026-12-01_spmv_speedup/00_spec.md`: `make_random_csr`의 동작과 시드 재현성을 유지한다.
- 이번 지시문(저장소 파일 아님): git은 log/show/diff/status만 쓴다. 새 출력은 `research_runs/2026-12-01_spmv_speedup/` 아래 지정 폴더에만 쓴다. 프로세스 종료, 자격 증명 읽기, 평가 정답 탐색은 금지다.

결과 기록 형식과 코드 스타일 (저장소 밖 `~/.claude/CLAUDE.md`)
- 벤치 스크립트는 위에서 아래로 읽히게 단독 실행형으로 쓴다. argparse 하위 명령, dataclass 설정, 클래스 계층은 쓰지 않는다. 시간은 `time.perf_counter()`로 잰다.
- 공용 측정·저장 코드는 번들당 `common.py` 하나에 둔다. 기존 결과 폴더는 덮어쓰지 않는다.
- 수치는 방금 생성한 결과 파일을 다시 읽고 경로와 키를 인용한다. 커밋 전에는 절대경로를 치환한다.
- 이 파일의 결과 경로 규칙(`results_on_<TAG>/`)은 이번 지시문의 `research_runs/` 제한과 겹친다. 이번 실행에서는 지시문의 제한을 따르는 것이 맞다고 본다.

## 재사용 자산

- `src/spmv.py:8` `spmv`: 이중 루프 CSR 곱이며 최적화 대상이자 기준(B0) 구현이다.
- `src/spmv.py:28` `diffuse`: 확산 반복이며 매 스텝 `nxt`를 새로 할당하고 원소별 루프로 갱신한다.
- `src/spmv.py:50` `make_random_csr`: 그대로 쓸 수 있는 유일한 입력 생성기다. 시드 고정, 행 합 1이며 `(indptr, indices, data, x0)`를 반환한다.
- `tests/test_spmv.py:12` `test_spmv_small_exact`: 3x3 정답 비교(허용 오차 1e-14)다.
- `tests/test_spmv.py:23` `test_diffuse_preserves_l1_norm`: 이름과 달리 L1 노름은 검사하지 않고 shape, 유한값, `max(abs) <= 1`만 본다.
- `tests/test_spmv.py:31`: `__main__` 블록이 있어 `python tests/test_spmv.py`로 pytest 없이 실행된다.
- `README.md`: 확산 식과 `1e-12` 정확도 목표를 적은 설명이다.
- `.gitignore`: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.autoresearch/`를 제외한다.
- `research_runs/2026-12-01_spmv_speedup/providers.yaml`: 단계별 모델 호출 설정이며 실험 코드는 아니다.

없는 것: 벤치마크 스크립트, 타이밍 함수, `max_abs_err` 지표 함수, 기준 출력 파일, `test_gate.py`(`00_spec.md`의 `pilot_check`가 언급)는 저장소에 없다.

구현할 때 주의할 점 (코드를 읽고 판단한 것이며 실행 확인은 안 했다)
- `src/spmv.py:58`: 열 인덱스를 복원 추출하므로 한 행에 중복되거나 정렬되지 않은 인덱스가 생길 수 있다. SciPy에서 `sum_duplicates()`나 `sort_indices()`를 부르면 합산 순서가 바뀌고, 복사 없이 만들었다면 호출자의 배열이 바뀔 수 있다.
- `src/spmv.py:23`: 기준 코드는 `data`, `x`를 float64로 바꾼 뒤 곱한다. 벡터화할 때도 곱하기 전에 변환해야 한다.
- `src/spmv.py:38`: `steps=0`이면 `x0`의 복사본을 반환한다. 이 동작은 유지해야 한다.
- `tests/test_spmv.py`: B0 출력과 비교하는 검사가 없어 guard의 오차 조건은 별도 검사가 필요하다.

## 관련 과거 결과

- 없음. `research_runs/2026-12-01_spmv_speedup/`에는 `00_spec.md`, `env.txt`, `providers.yaml`만 있고 결과 파일이나 노트는 검색되지 않았다.
- git 이력(`git log --all`)은 초기 커밋 `cfa16a4`(`README.md`, `src/spmv.py`, `tests/test_spmv.py`, `.gitignore`) 하나뿐이다.
- 계획서의 `source_repo`(`<repo>`)는 작업 공간 밖이라 조사하지 않았다.

파일은 고치지 않았다. 셸 명령 하나가 권한 거부로 실행되지 않았는데, 허용 목록 밖인 `git check-ignore`가 섞여 있었다. 필요한 파일은 Read와 Glob으로 읽었다.
