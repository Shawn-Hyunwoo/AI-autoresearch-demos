Controller가 파일럿을 돌렸을 때 8개 주장이 모두 guard에서 떨어졌는데, 원인은 채점 코드였고 실험 코드는 문제가 없었습니다. 이를 고친 뒤 세 스크립트를 다시 돌렸고 모두 오류 없이 끝났습니다.

**원인과 수정**
- controller는 `<result_dir>/<id>` 폴더를 첫 번째 인자로 넘깁니다. 그런데 `metrics.py`는 그 경로에 id를 한 번 더 붙여 `.../<id>/<id>/result.json`을 찾았습니다. 그래서 8개 주장 모두 FileNotFoundError가 났습니다(`03_pilot/run/score.json`).
- `evaluation/metrics.py:24`가 이제 `<claim_dir>/result.json`을 바로 읽습니다. 첫 줄 사용법 주석도 그에 맞게 고쳤습니다. 주석과 빈 줄을 빼면 정확히 50줄로 상한입니다.
- `evaluation/test_gate.py:8-9`도 controller와 똑같이 `<result_dir>/<id>`를 넘기도록 바꿨습니다. 이전 테스트가 이 문제를 놓친 것은 테스트도 같은 잘못된 경로 규칙을 썼기 때문입니다.
- 판정 기준, `prepare.py`, `run.sh`, `src/hutchpp_synthetic.py`는 바꾸지 않았습니다.

**확인 실행**
- `prepare.py`: 정상 종료했고 `inputs/main/config.json`을 썼습니다.
- `test_gate.py`: exit 0, "모두 통과", 15.7초 걸렸습니다.
- `03_pilot/run.sh`: d=1000, 20회 반복, AR_SEED=0으로 13.1초 걸렸습니다. 기존 결과 폴더를 덮어쓰지 않도록 새 폴더 `03_pilot/_selftest_result_fix/`에 썼습니다.

아래 표는 그 결과에 `metrics.py`를 방금 돌린 출력입니다. trend_ok는 주장의 경향(어느 방법이 더 작은지 등)이 맞는지, scale_ok는 값이 논문과 같은 자릿수인지를 뜻합니다.

| 주장 | guard | trend_ok | scale_ok | primary_metric |
|---|---|---|---|---|
| C1 | 통과 | 실패 | 통과 | 0.6328 |
| C2 | 통과 | 통과 | 통과 | 2.828e-06 |
| C3 | 통과 | 통과 | 통과 | 4.503e-05 |
| C4 | 통과 | 통과 | 통과 | 2.307e-04 |
| C5 | 통과 | 실패 | 통과 | 0.3289 |
| C6 | 통과 | 통과 | 통과 | -1.139 |
| C7 | 통과 | 통과 | 통과 | 2.455 |
| C8 | 통과 | 통과 | 통과 | 8657 |

- **C1 실패:** 차원을 줄인 탓입니다. ‖A‖_F/tr(A)는 d에 따라 달라지는 값이고, d=1000의 c=0.5에서는 약 0.044라서 논문의 0.02(d=5000)와 다릅니다. 이 0.044는 이번 실행의 출력이 아니라 이전 빌더 보고(`03_pilot/builder.md`)에서 가져왔고 손 계산과 맞습니다. d=5000에서는 맞을 것으로 예상하지만 아직 돌려 보지 않았습니다.
- **C5 실패:** 줄인 설정에서 경향이 맞지 않았습니다. 첫 시도 controller 로그(`03_pilot/run/run.log`)에서 c=0.5일 때 NA-Hutch++의 m=12 오차는 Hutchinson의 약 5.7배였고, 판정 기준은 3배 이내입니다. d=5000, 200회에서는 아직 확인하지 않았습니다.
- 파일럿 결과이므로 두 경우 모두 기준이나 설정을 바꾸지 않았습니다.

**알아둘 점**
- 논문 크기(d=5000, 200회)는 직접 재지 않았습니다. 이전 빌더는 약 8분 이상으로 추정했는데, 이는 run_timeout 5분을 넘을 수 있습니다. 반복 횟수를 줄이거나 시드를 병렬로 돌릴지는 재현 단계에서 정해야 합니다.
- git 상태는 그대로입니다. 추적되지 않은 파일은 `src/hutchpp_synthetic.py` 하나입니다.

**만든 파일**
- `src/hutchpp_synthetic.py`: 실험 코드입니다. 세 방법을 m 격자에서 돌려 주장 폴더마다 `result.json`을 쓰고, 크기를 줄였으면 `reduced.txt`도 남깁니다.
- `evaluation/prepare.py`: 논문 6.1절 설정(d, c 값, 반복 횟수, m 격자, NA-Hutch++ 상수, Q 시드)을 `inputs/main/config.json`에 씁니다. 숨길 정답이 없어 `AR_HIDDEN_DIR`에는 쓰지 않습니다.
- `evaluation/metrics.py`: `<claim_dir>/result.json`만 읽습니다. guard는 파일이 있는지, 값이 유한한 양수인지, 각 m에서 쓴 행렬-벡터 곱 횟수가 m과 같은지를 봅니다. 주장별 trend/scale 판정 기준은 결과를 보기 전에 정해 한 줄 주석으로 적어 두었습니다.
- `evaluation/test_gate.py`: (a) d=400 실제 실행 결과를 통과시키고, (b) 빈 파일, 폴더 없음, NaN, 행렬-벡터 곱 횟수 불일치를 guard 실패로 처리하는지 검사합니다.
- `03_pilot/run.sh`: d=1000, 20회, AR_SEED 시드 하나로 C1~C8 폴더에 결과를 씁니다.
