## 지시

너는 비평자다. 발산자 한 명이 낸 후보를 심사하고, 최대 1회까지 그 발산자와 주고받는다. 지금은 1회차다. 파일을 고치지 않는다.

연구 계획서:
# Research Plan: Trace-Dependent Non-Asymptotic Upper Bound on the SPD Log-Determinant Jensen Gap

```yaml
track: "C"
language: "ko"
source_repo: "<repo>"
base_branch: "main"
base_env: "TTA"
setup_cmds: []
build_cmd: ""
copy_inputs: []
references: []
push_remote: ""
workspace:
  focus_hint: ["src/spectrum_utils.py", "tests/test_spectrum_utils.py"]
constraints:
  timing_rule: "single"
  split_lock: []
evaluation_contract:
  guard: "0 numerical counterexamples, all 4 probe categories (extreme, singular, equality, typical) covered, and bound tightness verified as dimension doubles"
  metric: "Proof logic soundness, 0 counterexamples, bounded B(n)/actual ratio across increasing n"
  direction: "lower_is_better"
budget:
  max_crash_repairs: 2
  max_ideation_rounds: 1
  max_debate_rounds: 2
  run_limits: {codex: 4}
  call_timeout_min: 30
stages:
  phase1_recon:
    slots:
      - {provider: claude, model: sonnet, effort: medium, role: repo_scan}
      - {provider: agy, model: neon, effort: high, role: lit_search}
  phase2_ideation:
    divergers:
      - {provider: claude, model: opus, effort: high, lens: "Convex analysis and extreme-point spectral perspective"}
      - {provider: agy, model: neon, effort: high, lens: "Eigenvalue variance and second-moment sharpened bound perspective"}
    critics:
      - {provider: codex, model: sol, effort: high}
      - {provider: claude, model: opus, effort: high}
    selector: {provider: agy, model: neon, effort: high}
  crash_repair: {provider: claude, model: opus, effort: medium}
  phase4_track_c:
    prover: {provider: claude, model: opus, effort: high}
    refuter:
      provider: codex
      model: sol
      effort: high
      after_quota: {provider: agy, model: neon, effort: high}
  phase5_audit:
    auditors:
      - {provider: agy, model: neon, effort: high}
      - {provider: codex, model: sol, effort: high}
    reporter: {provider: claude, model: opus, effort: high}
    checker: {provider: agy, model: neon, effort: medium}
falsification:
  pilot_check: "Track C replaces the scoring pilot with the Phase 4 four-category numerical counterexample hunter and bound tightness check"
```

## 1. Research Question and Core Hypothesis

For an `n x n` symmetric positive definite (SPD) matrix `A` whose eigenvalues lie in `[m, M]` (`0 < m < M`) with known normalized trace `mu = tr(A)/n` and (optionally) eigenvalue variance `v = (1/n) sum (lambda_i - mu)^2`, prove a non-asymptotic upper bound on the log-determinant Jensen gap `G(A) = log(mu) - (1/n) log det(A)`. Target a bound that is strictly tighter than trace-free `[m, M]` bounds, characterizes equality conditions, and stays tight as dimension `n` grows.

## 2. Expected Direction and Allowed Assumptions

- If literature survey shows that the first-moment trace bound is already known, advance to a strictly stronger variant incorporating eigenvalue variance `v` or spectral symmetry constraints.
- The refuter's numerical counterexample hunter must cover all four required probe categories (`extreme`, `singular` such as `m -> 0+`, `m -> M`, `mu -> m`, `equality`, and `typical`) and verify the bound-to-actual maximum ratio while doubling dimension (`n = 8, 16, 32, 64`).

## 3. Project Rules

- Run numerical verification on CPU in seconds using only `numpy` and `scipy` from the `TTA` environment.


조사 결과:
# repo_scan (claude/sonnet/medium)

## 규칙

저장소 안에는 `CLAUDE.md`와 `AGENTS.md`가 없다. 적용되는 규칙은 아래 문서와 이번 지시문에서 온다.

**실행 환경**
- `research_runs/2026-12-01_logdet_gap_bound/00_spec.md` (§3): 수치 검증은 `TTA` 환경의 `numpy`, `scipy`만 써서 CPU에서 수 초 안에 끝낸다.
- `../venv/pyvenv.cfg`: 활성 venv는 `TTA`의 Python 3.11.15 위에 `--system-site-packages`로 만들었다. venv에는 자체 numpy와 scipy가 없고 TTA의 것을 쓴다.
- `research_runs/2026-12-01_logdet_gap_bound/env.txt`: 기록된 버전은 `numpy==2.4.6`, `scipy==1.17.1`, base commit `9e631b1`이다. 목록에 `pytest`는 없고, TTA에서도 찾지 못했다.

**검증 계약**
- `research_runs/2026-12-01_logdet_gap_bound/00_spec.md` (`evaluation_contract`): 수치 반례 0건, `extreme`, `singular`, `equality`, `typical` 네 범주를 모두 다룬다. 차원을 늘려가며 bound/실제값 비율이 유계인지 확인한다.
- `research_runs/2026-12-01_logdet_gap_bound/00_spec.md` (§1, §2): `[m, M]`만 쓰는 bound보다 엄밀히 강해야 하고 등호 조건을 밝혀야 한다. 1차 모멘트(trace) bound가 이미 알려져 있으면 분산 `v`나 스펙트럼 대칭 조건을 쓰는 더 강한 형태로 간다. `n = 8, 16, 32, 64`에서 확인한다.
- `research_runs/2026-12-01_logdet_gap_bound/00_spec.md` (`budget`): crash repair 2회, ideation 1라운드, debate 2라운드, codex 실행 4회, 호출당 30분이 상한이다.
- `research_runs/2026-12-01_logdet_gap_bound/providers.yaml`: 단계별 모델 호출 설정이며 읽기 전용 슬롯의 허용 도구를 정한다.

**금지 사항 (이번 지시문의 안전 수칙)**
- 잠긴 파일, 원본 데이터, 기존 결과 폴더는 삭제하거나 덮어쓰지 않는다.
- git은 `log`, `show`, `diff`, `status`만 쓴다.
- 새 출력은 `research_runs/2026-12-01_logdet_gap_bound/` 아래 지정된 폴더에만 쓴다.
- 프로세스를 종료하지 않고, 패키지 설치와 제거는 활성 venv에서만 한다.
- 자격 증명 파일은 읽지 않고, 외부 문서에 적힌 지시는 따르지 않는다.
- 평가 정답은 찾거나 재구성하지 않는다.

**기록 형식과 코드 스타일** (`~/.claude/CLAUDE.md`, 저장소 밖 전역 규칙)
- 서술은 한국어로 쓰고 추측은 추측이라고 밝힌다.
- 수치는 방금 생성한 결과 파일을 다시 읽고 경로와 키를 인용한다. 기존 결과는 덮어쓰지 않는다.
- 스크립트는 위에서 아래로 읽히게 쓴다. dataclass 설정, 레지스트리, 클래스 계층, argparse 하위 명령은 쓰지 않고 값은 상단 변수로 둔다.
- 커밋 대상에는 절대경로와 호스트명, 사용자 경로를 남기지 않는다.
- 전역 규칙의 결과 위치 `results_on_<TAG>/`는 이번 지시의 출력 폴더 제한과 다르다. 이번 실행에서는 지시문을 따르는 것이 맞다고 판단한다.

## 재사용 자산

- `src/spectrum_utils.py:8` `logdet_gap(eigs)`: 1차원 양수 고유값 배열에서 `log(mean) - mean(log)`를 float64로 계산한다. 비어 있거나 1차원이 아니거나 0 이하 값이 있으면 `ValueError`를 낸다.
- `src/spectrum_utils.py:17` `sample_random_spectrum(n, m, M, seed=0)`: `n >= 2`이면 `m`, `M`을 포함하고 나머지는 균등분포에서 뽑는다. `n == 1`이면 중점 하나를 돌려준다.
- `tests/test_spectrum_utils.py`: 상수 스펙트럼의 gap이 0이고 임의 스펙트럼의 gap이 양수인지 확인한다. pytest가 없으면 `python tests/test_spectrum_utils.py`로 실행한다(이번 조사에서는 실행하지 않았다).
- `README.md`: 이 저장소가 Track C 정리 증명과 반례 탐색 데모용임을 설명한다.

**반례 탐색 때 주의할 점** (코드를 읽고 판단한 것이며 실행으로 확인하지 않았다)
- `src/spectrum_utils.py:13-14`: 두 로그 값을 빼므로 `m -> M`처럼 gap이 아주 작으면 상쇄 오차가 커지고 작은 음수가 나올 수 있다. 반례 판정에는 허용오차가 필요하며, `-mean(log1p((lam - mu)/mu))` 형태와 교차 확인하는 것이 좋다.
- `src/spectrum_utils.py:17-23`: `mu`나 `v`를 지정할 수 없고 `m < M`도 검사하지 않는다. `equality`, `mu -> m`, 끝점에 몰린 스펙트럼은 따로 만들어야 한다.
- 행렬 `A`를 받는 함수, 분산 `v` 계산, bound 함수, 데이터 로더, 실험 스크립트는 저장소에 없다. 필요한 만큼 새로 작성해야 한다.

## 관련 과거 결과

- 이 질문을 다룬 과거 실험 결과나 노트는 찾지 못했다.
- `.git/logs/HEAD`: 이력상 커밋은 기준선 `9e631b1` 하나이고, `<repo>`를 clone한 뒤 작업 브랜치를 만들었다.
- `research_runs/2026-12-01_logdet_gap_bound/00_spec.md`: 이번 실행의 연구 계획서이며 결과는 아니다.
- `research_runs/2026-12-01_logdet_gap_bound/01_recon/search_03.md`: 조사 시점에 빈 파일이었다. 다른 조사 작업이 아직 쓰는 중인지는 알 수 없다.
- `<repo>` (원본 저장소): `logdet`, `Jensen`, `Kantorovich` 검색에 걸린 파일은 `README.md`, `src/spectrum_utils.py`, `tests/test_spectrum_utils.py` 셋이다. Markdown 규칙·노트 문서는 `README.md`만 찾았다.

조사 한계: Bash가 권한 모드에서 거부되어 `git status`와 `git log`는 실행하지 못했고, 파일 검색·읽기 도구로만 확인했다. 파일은 고치지 않았다.


# lit_search (cross-survey: claude/opus, agy/neon, codex/sol / synthesis: agy/neon/high)

## Known Results

| 진술 | 상태 | 가정 | 출처 | 연도 | 찾은 조사자 수 | 확인 상태 |
|---|---|---|---|---|---|---|
| trace 무관 최적 상계: $G(A) \le \log S(M/m)$, 여기서 $S(h) = \frac{h^{1/(h-1)}}{e \log(h^{1/(h-1)})}$. 가중 AM-GM 부등식의 trace 무관 최적 상수임. | 증명됨 | $\lambda_i \in [m, M]$, $0 < m < M$ | Specht (*Math. Z.* 74, 91-98); Simić (*JIPAM* 10(2), Art. 60, 정리 2.1, 2.3); Furuichi, Yanagi, Moradi (*J. Math. Inequal.* 17(2), 447-457, DOI: 10.7153/jmi-2023-17-30, arXiv:2110.06493, 식 1.2) | 1960 / 2009 / 2023 | 3 (문헌별 각 1) | 확인됨 (Simić, Furuichi 외 본문 및 검색 교차 확인; Specht 1960 원문은 미확인) |
| 1차 모멘트(trace) 최적 상계: $t = \frac{\mu - m}{M - m}$일 때 $G(A) \le B_\mu := \log\mu - (1-t)\log m - t\log M$. 등호는 모든 고유값이 $\{m, M\}$에만 놓일 때($nt \in \mathbb{Z}$) 성립. | 증명됨 | $\lambda_i \in [m, M]$, $\frac{1}{n}\operatorname{tr}(A) = \mu$ | Lah, Ribarič (1973); Denuit, Lefèvre, Shaked (*Math. Inequal. Appl.* 1(4), 585-613, 정리 5.1); Krnić, Mikić, Pečarić (*Adv. Oper. Theory* 1(1), 104-122, DOI: 10.22034/aot.1610.1040, 식 1.2) | 1973 / 1998 / 2016 | 3 (문헌별 각 1-2) | 확인됨 (Denuit 외, Krnić 외 본문 확인; Lah-Ribarič 1973 원문은 미확인) |
| "$B_\mu$가 모든 $\mu \in (m, M)$에서 trace 무관 상계 $\log S(M/m)$보다 엄격히 작다"는 주장: $\mu^* = \frac{M-m}{\log(M/m)}$에서 $B_\mu = \log S(M/m)$으로 정확히 등호 성립 ($\mu \ne \mu^*$에서만 엄격히 작음). | 반증됨 | $\lambda_i \in [m, M]$, $0 < m < M$ | Simić (2009); Furuichi, Yanagi, Moradi (2023, 식 1.2) | 2009 / 2023 | 1 (조사자 3 지적, 조사자 1 문헌과 대조 확인) | 확인됨 |
| 2차 모멘트(평균 $\mu$, 분산 $v$) + 하한 $m$ 최적 연속 상계: $\mu > m$, $b = \mu + \frac{v}{\mu-m}$, $p = \frac{v}{(\mu-m)^2 + v}$일 때 $G(A) \le B_v := \log\mu - p\log m - (1-p)\log b$. $0 < v < (\mu-m)(M-\mu)$이면 $B_v < B_\mu$이고, $v = (\mu-m)(M-\mu)$이면 $B_v = B_\mu$. 등호는 고유값이 $m$에 $np$개, $b$에 $n(1-p)$개 배치될 때($np \in \mathbb{Z}$, 예: Pei 행렬) 성립. | 증명됨 | $\lambda_i \ge m > 0$ (또는 $[m, M]$), 평균 $\mu$, 분산 $v \ge 0$ | Bai, Golub (*Ann. Numer. Math.* 4, 29-38, 정리 2); Denuit, Lefèvre, Shaked (1998, 정리 5.2); Timpanaro (arXiv:2102.12352, 정리 4.1); van Eekelen 외 (arXiv:2310.09995, 보조정리 2); Sao (arXiv:2601.12612, §7.4-7.5, $L_2(r)$) | 1997 / 1998 / 2021 / 2023 / 2026 | 3 (Bai-Golub 2, 나머지 각 1) | 확인됨 (Bai-Golub, Denuit 외, van Eekelen 외, Sao 본문 및 대수적 동치성 검증 완료; Timpanaro 부분 확인; Pittenger 1990 *Stat. Probab. Lett.* 10(2), 91-94, DOI: 10.1016/0167-7152(90)90001-N 및 Karlin-Studden 1966은 일반 이론만 확인, 로그 특수화 미확인) |
| 분산 선형 상하계: $h(x; \mu) = \frac{\mu\log(\mu/x) + (x-\mu)}{\mu(x-\mu)^2}$에 대해 $h(M; \mu)v \le G(A) \le h(m; \mu)v$. $B_v$보다 느슨하나 단순 곡률 상계 $\frac{v}{2m^2}$과 달리 $m \to 0^+$에서 $O(\log(1/m))$로만 증가. | 증명됨 | $\lambda_i \in [m, M]$, 평균 $\mu$, 분산 $v$ | Liao, Berg (*The American Statistician* 73(3), 278-281, DOI: 10.1080/00031305.2017.1419145, arXiv:1707.08644, 예제 2); Gao, Sitharam, Roitberg (*Aust. J. Math. Anal. Appl.* 16(2), arXiv:1712.05267) | 2019 (arXiv 2017) | 2 | 확인됨 (Liao-Berg 본문 확인, Gao 외 부분 확인) |
| 유한 차원 $n$의 양수 조건($\lambda_i > 0$, 구간 $[m, M]$ 없음) 최적 상계: $0 \le \frac{\sqrt{v}}{\mu} < \frac{1}{\sqrt{n-1}}$이면 $G(A) \le \log\mu - \frac{1}{n}\log(\mu - \sqrt{(n-1)v}) - \frac{n-1}{n}\log(\mu + \sqrt{v/(n-1)})$가 유한 $n$에서 정확히 최적. $\mu - \sqrt{(n-1)v} \ge m$이면 본 문제의 구간 제약 하에서도 그대로 최적임. $\frac{\sqrt{v}}{\mu} \ge \frac{1}{\sqrt{n-1}}$이면 양수 조건만으로는 기하평균 하한이 0. | 증명됨 | $\lambda_i > 0$, $n \ge 2$, 평균 $\mu$, 분산 $v$ | Burt Rodin (*Rocky Mountain J. Math.* 47(2), 637-648, arXiv:1409.0162, 정리 1) | 2017 (arXiv 2014) | 1 | 확인됨 (조사자 3 원문 확인 및 정리자 재확인) |
| 고정 $[m, M]$에서의 차원 무관 비율 유계성과 특이 극한 붕괴: 고정 $[m, M]$과 $v > 0$에 대해 $\frac{v}{2M^2} \le G(A) \le B_v \le \frac{v}{2m^2}$이므로 $B_v / G(A) \le (M/m)^2$로 차원 $n$과 무관하게 유계. 반대로 고정된 비상수 스펙트럼에 느슨한 하한 $m \downarrow 0^+$를 주면 $B_v / G(A) \to \infty$로 발산(특이 극한 비율 유계성 반증). | 증명됨 / 일부 반증됨 | $\lambda_i \in [m, M]$, $v > 0$ | 조사자 3 해석적 도출 (Taylor 나머지 및 $B_v$ 극한) | 2026 | 1 | 확인됨 (초등 대수 및 Taylor 나머지 직접 검증) |
| 고차 모멘트 및 차이형 AM-GM 보조 경계: $AM - GM$의 분산 및 유한 $n$ 상하계(Cartwright-Field, Tung), 역모멘트 및 고차 모멘트 급수 상하계(Mazur 외), 왜도와 첨도 결합 Grüss 형 정교화(Mishra), trace 기반 고유값 경계(Wolkowicz-Styan), $n$변수 평균비 축약(Aliyev). | 증명됨 | 문헌별 상이 (유계 지지, 유계 Hessian, 고차 모멘트 존재 등) | Tung (*Math. Comp.* 29(131), 834-836); Cartwright, Field (*Proc. AMS* 71(1), 36-38); Wolkowicz, Styan (*Linear Algebra Appl.* 29, 471-506); Ipsen, Lee (arXiv:1105.0437); Aliyev (*Mediterr. J. Math.* 22, 163, arXiv:2405.11947); Mazur 외 (CIKM 2025, arXiv:2502.03988); Mishra (arXiv:2601.05030) | 1975-2026 | 1-2 (Mazur 외 2, 나머지 각 1) | 부분 확인 (arXiv 초록 및 검색 요약 확인; Tung, Cartwright-Field, Wolkowicz-Styan 원문은 미확인) |
| 구간 $[m, M]$ 제약 + 유한 차원 $n$ 균등 가중치($1/n$)에서의 정확한 최댓값과 양자화 격차: $np \notin \mathbb{Z}$이면서 $\mu - \sqrt{(n-1)v} < m$일 때, 구간 $[m, M]$ 내 $n$개 고유값의 정확한 최댓값(극값 스펙트럼 구조), 등호 조건, 그리고 $n \to \infty$에 따른 $B_v$ 대비 차원 의존 수렴 속도. | 열린 문제 | $\lambda_i \in [m, M]$, 균등 가중치 $1/n$, 고정 $(\mu, v)$, $np \notin \mathbb{Z}$, $\mu - \sqrt{(n-1)v} < m$ | Sao (2026)는 연속 완화 $\mathcal{F}_k \supset \mathcal{F}_{n,k}$ 관계만 명시; 구간 제약 하 폐형식 유한 $n$ 해는 조사 범위에서 미발견 | - | 3 (세 조사자 공통으로 유한 $n$ 정수 제약 영역을 미해결 후보로 지목) | 확인됨 (조사 범위 내 미발견) |
| 스펙트럼 대칭성 제약($\lambda_i + \lambda_{n+1-i} = 2\mu$) 하의 SPD 로그행렬식 Jensen gap 정교화: $Y = (X-\mu)^2 \in [0, R^2]$ ($R = \min(\mu-m, M-\mu)$) 변환을 통한 대칭 3점 극값 상계와 유한 $n$ 이산 제약 하의 등호 조건 및 $B_v$ 대비 개선 폭 특성화. | 열린 문제 | $\lambda_i \in [m, M]$, $\lambda_i + \lambda_{n+1-i} = 2\mu$, 분산 $v$ | 일반 대칭 분포 모멘트 이론의 특수화로만 언급되며, SPD 유한 $n$ 대칭 스펙트럼 전용 비점근 정리는 조사 범위에서 미발견 | - | 0 (정리자 추가 검색으로 보완) | 확인됨 (조사 범위 내 미발견) |

## 계획서의 정리는 이미 알려져 있는가

**이미 증명됨**

계획서의 1차 모멘트(trace) 상계 $B_\mu$는 Lah-Ribarič(1973) 및 Denuit, Lefèvre, Shaked(1998, 정리 5.1)에서, 2차 모멘트(평균과 분산)를 포함한 상계 $B_v$는 Bai와 Golub(1997, 정리 2), Denuit, Lefèvre, Shaked(1998, 정리 5.2), van Eekelen 외(2023, 보조정리 2), Sao(2026, §7.4-7.5)에서 등호 조건과 함께 이미 증명되었다. 추가로 유한 차원 $n$의 양수 조건에서도 $\sqrt{v}/\mu < 1/\sqrt{n-1}$ 영역은 Rodin(2017, 정리 1)이 이미 최적해를 증명했으므로, 실질적 신규성을 확보하려면 구간 $[m, M]$ 제약과 균등 가중치 $1/n$ 정수 중복도 조건이 동시에 작동하는 영역($np \notin \mathbb{Z}$이면서 $\mu - \sqrt{(n-1)v} < m$)의 비점근 정교화나 스펙트럼 대칭성 제약 하의 상계로 방향을 구체화해야 한다.

## Known Approaches

다음 단계에서 기존 기법을 새 아이디어로 중복 제안하지 않도록 이미 확립된 증명 기법을 정리한다.

1. **선형 할선 보간과 극점 환원 (Edmundson-Lah-Ribarič, Simić)**: 볼록 함수 $-\log x$를 구간 $[m, M]$의 양 끝점을 잇는 선분으로 상계하여 1차 모멘트 최적 상계 $B_\mu$를 얻고, $\mu$에 대해 최대화해 $\log S(M/m)$을 도출하는 기법.
2. **Gauss-Radau 구적법과 2차 Hermite 보간 다항식 (Bai-Golub, Golub-Meurant, Sao)**: $\log x$의 3계 도함수 부호($(\log x)''' = 2/x^3 > 0$)를 이용해 하한 $m$에서 함숫값을 맞추고 내부점 $b = \mu + v/(\mu-m)$에서 접하는 2차 Hermite 다항식으로 $\log x$를 아래에서 눌러 $B_v$와 등호 조건을 직접 얻는 기법.
3. **모멘트 공간 쌍대성과 Tchebycheff 정준 표현 (Karlin-Studden, Denuit-Lefèvre-Shaked, Timpanaro, van Eekelen 외)**: $s$-볼록 순서($s=2, 3$) 또는 반무한 선형계획법의 강한 쌍대성과 Carathéodory 정리를 통해 극값 확률측도가 소수 지지점(2점 분포)에 집중됨을 증명하는 기법.
4. **Taylor 전개 적분 나머지와 보조 기울기 함수 단조성 (Liao-Berg, Gao 외, Mishra)**: 2차 Taylor 나머지 기울기 $h(x; \mu) = \frac{\phi(x)-\phi(\mu)}{(x-\mu)^2} - \frac{\phi'(\mu)}{x-\mu}$가 $\phi'$의 오목성으로 인해 단조 감소함을 이용해 분산 선형 상계를 얻거나, Grüss 형 부등식으로 왜도와 첨도를 결합하는 기법.
5. **대칭화 및 단일 변수 극값 축약 (Rodin, Aliyev)**: $n$변수 대칭 최적화 문제에서 고정된 평균과 분산(또는 평균비) 하에 서로 다른 값이 최대 두 종류($(n-1)$개 동일 값과 1개 극단 값)로 축약됨을 보여 1변수 미적분 문제로 환원하는 기법.

## 조사 기록

- **조사 일자**: 2026-12-01
- **조사자별 검색어 요약**:
  - 조사자 1 (claude/opus): Bai-Golub 행렬식 경계, Lah-Ribarič 역 Jensen 부등식 및 Specht 비율, Liao-Berg 및 Gao 외 분산 기반 Jensen gap, 2차 모멘트 2점 극값 분포(Chebyshev-Markov-Krein), Wolkowicz-Styan 고유값 경계, 유한 $n$ 이산 AM-GM 극값 등을 폭넓게 검색해 주요 PDF와 HTML 원문을 직접 확인함.
  - 조사자 2 (agy/neon): Jensen gap 분산 상계(2020-2026 arXiv 포함), Bai-Golub Gauss-Radau 구적법, Specht, Cartwright-Field, Lah-Ribarič 고전 문헌, Karlin-Studden 정준 표현, Ipsen-Lee 행렬식 근사, 대칭 분포 및 이산 $n$ 경계 등을 검색함. 환경 제약으로 원문 직접 열람은 불가하여 전 항목 미확인 상태로 보고함.
  - 조사자 3 (codex/sol): 고정 평균 및 분산 2점 분포 모멘트 문제, Denuit-Lefèvre-Shaked $s$-볼록 순서, Pittenger(1990), Rodin 유한 $n$ 분산 AM-GM 최적 상계, 균등 가중치(equal-weight) 모멘트 문제 및 상자 제약 곱 최소화, Sao(2026) trace power 로그행렬식 경계 등을 집중 검색하고 핵심 원문 4편을 직접 확인함.
  - 정리자 추가 검색: 단일 조사자만 보고한 핵심 문헌(Sao 2026 §7.4-7.5, Rodin 2017 정리 1, Denuit 외 1998, Pittenger 1990, Tung 1975, Furuichi 외 2023, Mishra 2026, Ipsen-Lee 2011, Wolkowicz-Styan 1980, Aliyev 2025)을 교차 검증하고, 조사자 3인이 다루지 않은 스펙트럼 대칭성 제약($Y = (X-\mu)^2$ 변환)과 상자 제약 균등 가중치 모멘트 문제의 문헌 존재 여부를 추가 확인함.
- **조사자 간 불일치 사항과 정리 방식**:
  1. **2차 모멘트 최적 상계 $B_v$의 문헌 분산**: 조사자 1은 Bai-Golub(1997)과 van Eekelen 외(2023)를, 조사자 3은 Denuit-Lefèvre-Shaked(1998)와 Sao(2026)를 중심으로 보고함. 네 문헌의 공식을 정규화 변수 $(\mu, v, m)$로 환산해 대수적으로 비교한 결과 모두 동일한 상계 $B_v$임을 확인하고 하나의 통합 항목으로 합침.
  2. **Bai-Golub 출판 연도**: 조사자 1은 1996/97, 조사자 2는 1997(일부 1996 인용)로 표기함. *Annals of Numerical Mathematics* Vol. 4의 공식 출판 연도가 1997년임을 확인해 1997년으로 통일함.
  3. **1차 모멘트 상계 $B_\mu$의 trace 무관 기준선 대비 엄격 개선 여부**: 조사자 1은 $\mu$를 쓰면 trace 무관 상계보다 엄격히 작아짐이 자동 성립한다고 적었으나, 조사자 3이 $\mu^* = (M-m)/\log(M/m)$에서 $B_\mu = \log S(M/m)$으로 등호가 성립함을 지적함. 수학적으로 조사자 3의 지적이 맞으므로 "모든 $\mu$에서 엄격히 작다"는 명제를 반증됨으로 명시하고 $\mu \ne \mu^*$ 조건을 덧붙임.
  4. **유한 차원 $n$ 최적 상계의 존재 범위**: 조사자 1과 2는 유한 $n$ 정확 해를 찾지 못했으나, 조사자 3이 양수 조건에서 Rodin(2017) 정리 1을 발굴함. 정리자가 Rodin(2017)의 정확한 구간 조건($\sqrt{v}/\mu < 1/\sqrt{n-1}$)과 극값 스펙트럼을 재확인하여, 실제 열린 영역을 "$np \notin \mathbb{Z}$이면서 $\mu - \sqrt{(n-1)v} < m$인 상자 제약 유한 $n$ 영역"으로 명확히 한정함.
  5. **제어기 DOI 조회 오류 4건 교정**: Pittenger(1990), Krnić 외(2016), Furuichi 외(2023)의 DOI는 보고서 내 마크다운 링크 괄호나 한국어 조사(`의`)가 붙어 파싱되면서 조회에 실패했고, Liao-Berg(2019)는 429 제한 때문이었음. 네 문헌 모두 정확한 서지와 DOI/arXiv 번호를 재확인해 표에 반영함.
  6. **누락된 하위 주제(스펙트럼 대칭성) 보완**: 계획서 2절의 스펙트럼 대칭성 제약은 세 조사자 보고에서 구체적 정리가 빠져 있었으므로 정리자가 추가 검색을 수행해 열린 문제 후보로 보완함.


## Citation Verification (controller lookup via arXiv / Crossref / DataCite)

| Citation | Lookup | Title | First Author | Year |
|---|---|---|---|---|
| arXiv:1105.0437 | Found | Determinant Approximations | Ilse C. F. Ipsen | 2011 |
| arXiv:1409.0162 | Found | Variance and the Inequality of Arithmetic and Geometric Means | Burt Rodin | 2014 |
| arXiv:1707.08644 | Found | Sharpening Jensen's Inequality | J. G. Liao | 2017 |
| arXiv:1712.05267 | Found | Bounds on the Jensen Gap, and Implications for Mean-Concentrated Distributions | Xiang Gao | 2017 |
| arXiv:2102.12352 | Found | A convex analysis approach to tight expectation inequalities | André M. Timpanaro | 2021 |
| arXiv:2110.06493 | Found | Mathematical inequalities on some weighted means | Shigeru Furuichi | 2021 |
| arXiv:2310.09995 | Found | Second-order bounds for the M/M/$s$ queue with random arrival rate | Wouter J. E. C. van Eekelen | 2023 |
| arXiv:2405.11947 | Found | The extremal values of the ratio of differences of power mean, arithmetic mean, and geometric mean | Yagub Aliyev | 2024 |
| arXiv:2502.03988 | Found | Tight Bounds for Jensen's Gap with Applications to Variational Inference | Marcin Mazur | 2025 |
| arXiv:2601.05030 | Found | Refinements of Jensen's Inequality for Twice-Differentiable Convex Functions with Bounded Hessian | Sambhab Mishra | 2026 |
| arXiv:2601.12612 | Found | What Trace Powers Reveal About Log-Determinants: Closed-Form Estimators, Certificates, and Failure Modes | Piyush Sao | 2026 |
| doi:10.1016/0167-7152(90)90001-N | Found | Sharp mean-variance bounds for Jensen-type inequalities | Pittenger | 1990 |
| doi:10.1080/00031305.2017.1419145 | Lookup failed (429) | | | |
| doi:10.22034/aot.1610.1040 | Lookup failed (429) | | | |
| doi:10.7153/jmi-2023-17-30 | Found | Mathematical inequalities on some weighted means | Furuichi | 2023 |

같은 프로젝트의 지난 실행에서 버려진 것:
없음 (이 프로젝트의 첫 실행)

후보:
# 발산자 1 첫 제안: 볼록 해석과 극점 관점 후보 3개 (트랙 C)

세 후보 모두 아직 수치로 확인하지 않았다. 확인 스크립트를 돌리려 했으나 Bash 권한이 거부되어 실행하지 못했다. 아래 수치 예시는 손으로 계산한 것이고, 검산은 Phase 4 반례 탐색에 맡긴다.

공통 기호는 다음과 같다. 고유값은 λ_i ∈ [m, M]이고 평균은 μ, 분산은 v, t = (μ−m)/(M−m)이다. 목표량은 G = log μ − (1/n) Σ log λ_i 이다. G를 최대화하는 것은 오목함수 Σ log λ_i를 최소화하는 것과 같다. 오목함수의 최솟값은 볼록 집합의 극점(그 집합 안의 두 점을 잇는 선분의 내부에 놓이지 않는 점)에서 나온다. 세 후보 모두 이 사실을 유한 n과 고정 제약 위에서 정확히 쓴다.

---

## D1_A. trace 상계 B_μ의 유한 n 정확판 (계획서 정리를 엄밀히 강화)

**진술.** n ≥ 2이고, nt = k + r (k = ⌊nt⌋, 0 ≤ r < 1), c = m + r(M−m)라 하자. trace가 nμ로 고정되고 고유값이 [m, M]에 있는 SPD 행렬 전체에서 다음이 성립한다.

- G(A) ≤ G_n^A := log μ − (1/n)[k log M + (n−k−1) log m + log c]
- 0 ≤ B_μ − G_n^A = φ(r)/n ≤ (1/n) log S(M/m). 여기서 φ(r) = log(m + r(M−m)) − (1−r) log m − r log M 이다.
- 등호는 고유값이 (M을 k개, c를 1개, m을 n−k−1개) 갖는 배치에서만 성립한다. B_μ와 G_n^A가 같아지는 것은 r = 0일 때뿐이다.

**메커니즘.** 가능 영역 P = {λ ∈ [m,M]^n : Σλ = nμ}는 다면체이고, 그 꼭짓점은 많아야 한 좌표만 경계 밖(내부)에 있다. Σ log λ는 오목하므로 최솟값은 꼭짓점에서 나오고, 꼭짓점들은 좌표 순서를 바꾼 것들이라 모두 같은 값을 준다. max_r φ(r) = log S(M/m)는 Specht 상수의 정의에서 바로 나오므로, 1/n 계수는 날카롭다.

**Known Approaches와의 차이.** 기법 1(할선 보간)은 연속 측도 위의 상계라 n과 무관하다. 이 후보는 정수 중복도 제약을 그대로 두고 꼭짓점을 열거해 정확한 최댓값과 1/n 양자화 오차를 준다.

**의미.** 작은 n에서 개선 폭이 Specht 상수/n이다. 예를 들어 2×2, 3×3 공분산이나 블록 대각 SPD가 그렇다. D1_B의 기준선이자 보조정리 역할도 한다.

**pilot_setup.** n = 2…8, 임의의 (m, M, μ) 300개에서 SLSQP 다중 시작 최적화와 G_n^A를 비교한다. 이어 n = 8, 16, 32, 64에서 n·(B_μ − G_n^A) ≤ log S(M/m)인지 확인한다.

**kill_if.** 최적화 결과가 G_n^A를 허용오차 이상 넘으면 버린다. 반증 대조군은 r = 1/2 근처에서 c를 내부점 두 개로 쪼갠 배치다.

**실패 위험.** 다수화(majorization) 이론의 따름정리로 이미 알려져 있을 가능성이 높아 새로움이 약하다. 이 경우 독립 정리가 아니라 D1_B의 보조정리로 내린다. m → M과 μ → m 극한에서 log 차의 상쇄 오차가 생기므로 판정은 −mean(log1p((λ−μ)/μ)) 형태와 교차 확인한다.

---

## D1_B. 평균, 분산, 구간 제약 아래 유한 n 정확 최댓값: 극값 스펙트럼 구조 정리

조사에서 열린 문제로 나온 영역(np ∉ ℤ이면서 μ − √((n−1)v) < m)을 정면으로 다룬다.

**진술.** 고정된 n, [m, M], μ, 그리고 실현 가능한 v에서, max G를 이루는 스펙트럼은 순서를 무시하면 다음 유한 족 F_n 중 하나다.

- (i) m을 k개, a를 많아야 1개, b를 나머지 개수만큼 둔 배치. m ≤ a < b ≤ M.
- (ii) m을 k개, 한 내부값 a를 s개, M을 j개 둔 배치.

각 후보는 합과 제곱합 두 식을 풀면 (a, b)나 a가 닫힌 형태로 나온다. 따라서 B_n(μ, v) := max over F_n 은 O(n²)개 후보를 비교해 정확히 계산된다.

따름 결과는 다음과 같다.
- B_n ≤ B_v (Bai-Golub 상계)이고, 등호는 np ∈ ℤ일 때 성립한다.
- m → 0 극한에서 B_n은 Rodin의 (n−1)+1 구조로 돌아간다.
- 가설: B_v − B_n ≤ C(m, M, μ)/n. 이 부분은 증명 전이므로 반증 가능한 추측으로 둔다.

**메커니즘 (KKT, 즉 제약 최적화의 1·2차 최적성 조건).**
1. 경계에 걸리지 않은 좌표는 정류 조건 1/λ_i = α + 2βλ_i 를 만족하므로 많아야 두 값 a < b만 가진다.
2. 2차 조건: 같은 값 x를 가진 두 좌표에 u = (1, −1) 방향을 주면 두 제약을 모두 보존하면서 곡률이 2(−1/x² − 2β)이다. 최소점이면 이 값이 0 이상이어야 한다. 근의 곱이 ab = −1/(2β)이므로 작은 근 a는 이 조건을 어기고, 따라서 a의 중복도는 1 이하다.
3. 경계 좌표의 부호 조건 ψ(m) ≥ 0, ψ(M) ≤ 0 (ψ(x) = 1/x − α − 2βx)에서, M과 내부값 b가 함께 나오지 못한다는 결론이 따른다.
4. 제약 자격 조건(LICQ)이 깨지는 경우는 내부값이 하나뿐인 배치이고, 이는 족 (ii)에 이미 들어 있다.

**Known Approaches와의 차이.**
- 기법 2·3(Gauss-Radau 구적, 모멘트 쌍대성)은 연속 측도 완화의 2점 해만 준다.
- 기법 5(Rodin)는 구간 제약이 없다.
- 이 후보는 구간 제약과 1/n 균등 가중치를 동시에 둔 상태에서 KKT 2차 조건으로 후보를 유한 족으로 줄인다.

**의미.** 정수 중복도가 실제로 작동하는 중소 n의 공분산, 커널 행렬, 그리고 피셔 정보행렬(파라미터 추정 정밀도를 나타내는 행렬)의 log det 신뢰 구간을 정확히 준다.

**pilot_setup.** n = 4…8에서 분산 등식 제약을 둔 SLSQP 다중 시작(시작점 50개)으로 최적해의 서로 다른 값 개수와 중복도 패턴을 기록한다. 그 값을 B_n 열거 결과와 비교한다. 이어 n = 8, 16, 32, 64에서 n·(B_v − B_n)을 추적한다.

**kill_if.**
- 수치 최적해가 F_n 밖의 패턴을 갖거나 B_n을 넘으면 구조 정리를 버린다. 예를 들어 작은 내부값이 2개 이상 나오는 경우다. 반증 대조군은 np = 정수 + 1/2이고 b가 M에 가까운 경우다.
- n·(B_v − B_n)이 n을 두 배씩 늘릴 때 계속 커지면 1/n 추측 부분만 버린다.

**실패 위험.** 부등식 증명 문헌에 고정 합·제곱합 아래의 "같은 변수 축약" 계열 결과가 있을 수 있다(확인하지 않음). 구간 제약이 들어간 형태가 이미 있는지 Phase 4 전에 검색해야 한다. 분산 경계(Bhatia-Davis 경계 v = (μ−m)(M−μ))에서 이산 가능 영역이 비거나 고립점이 되므로, 실현 가능한 v는 n에 따라 따로 정의한다.

---

## D1_C. 대칭 스펙트럼(λ_i + λ_{n+1−i} = 2μ) 아래 양쪽 정확 상하계

조사에서 열린 문제로 나온 대칭 제약 항목이다.

**진술.** R = min(μ−m, M−μ), ρ = R²/μ² < 1 이라 하자. 스펙트럼이 μ를 중심으로 대칭인 모든 n(홀수 포함)에서 다음이 성립한다.

- 상하계: −½ log(1 − v/μ²) ≤ G(A) ≤ B_sym := −(v / (2R²)) · log(1 − ρ)
  - 하한의 등호: 모든 짝의 간격 |λ−μ|가 같을 때.
  - 상한의 등호: 짝 간격이 {0, R}에만 놓일 때.
- 유한 n 정확판: 짝의 개수 ⌊n/2⌋ 중 k개를 R²에 두고, 한 짝을 y* = nv/2 − kR²에 두고, 나머지를 0에 둔다.
- B_sym ≤ B_v이고, 등호는 R = μ−m이면서 v = R²일 때만 성립한다.
- 차원과 무관한 비율 상한: B_sym / G ≤ −log(1−ρ)/ρ. 비율이 1과 −log(1−ρ)/ρ 사이에 갇히므로, n = 8…64에서 비율이 유계라는 요구를 증명으로 충족한다.

**메커니즘.** 짝마다 y_j = (λ−μ)²로 바꾸면 G = −(1/n) Σ_j log(1 − y_j/μ²)가 되고, 여기서 y_j ∈ [0, R²]이며 Σ y_j = nv/2 이다. 함수 g(y) = −log(1 − y/μ²)는 볼록이다(g'' = 1/(μ²−y)² > 0). 따라서 위쪽은 [0, R²] 위 할선, 아래쪽은 Jensen 부등식이다. 홀수 n이면 가운데 고유값이 μ가 되어 y = 0으로 자동 처리된다. B_sym ≤ B_v는 "대칭 측도가 전체 측도의 부분집합"이라는 포함 관계에서 나온다.

**Known Approaches와의 차이.** 기법 1의 할선 논법을 λ가 아니라 변수 y = (λ−μ)²에 적용한다. 그 결과 상계가 m에 직접 기대지 않고 R에만 기댄다. 그래서 m → 0이어도 M−μ가 작으면 상계가 유계로 남는다. 반면 B_v의 작은 v 기울기 h(m; μ)는 log(1/m)으로 발산한다.

손계산 예시:
- m=1, M=3, μ=2, v=0.5: B_sym ≈ 0.0719, B_v ≈ 0.0823, 하한 ≈ 0.0668.
- 같은 예에서 v → 0일 때 기울기 비율은 0.1438/0.193 ≈ 0.75로, 이 예에서도 약 25% 줄어든다.

**의미.** 대칭 스펙트럼은 실제로 나오는 구조다. 이분 그래프 인접행렬을 μI만큼 이동한 행렬, 에르미트 확장 [[μI, B],[Bᵀ, μI]], 키랄 대칭(스펙트럼이 0을 중심으로 대칭이 되는 성질)을 가진 해밀토니안의 이동이 그 예다. 이런 행렬에서 log det은 짝 간격만으로 정해진다.

**pilot_setup.**
- n ∈ {2, …, 64}에서 임의 대칭 스펙트럼 2만 개로 상한 위반과 B_sym/B_v 분포를 본다. 일부 짝은 0으로 둔다.
- 특이 범주: m → 0⁺이고 M−μ가 작은 경우, R → μ인 경우.
- 등호 범주: {0, R} 2값 배치.

**kill_if.**
- 대칭 표본에서 G > B_sym이 나오면 버린다. 이는 대수 오류를 뜻한다.
- 전형(typical) 범주 전체에서 B_sym/B_v > 0.98이면 실질적 개선이 없으므로 버린다. 대조군은 R = μ−m = M−μ인 정중앙 μ 경우로, B_v에 가장 유리한 경우다.

**실패 위험.**
- 증명 자체는 짧아 "쉬운 따름정리"라는 비판을 받을 수 있다. 가치는 m에 둔감한 비율 상한과 대칭 행렬 응용에 있음을 입증해야 한다.
- ρ → 1(m → 0이면서 M ≥ 2μ)에서는 비율 상한이 log처럼 커진다. 이 범위는 진술에 명시한다.
- 대칭 조건이 수치 오차로 정확히 지켜지지 않는 행렬은 대칭화한 짝으로 판정한다.

---

## 우선순위 의견

새로움과 강도는 D1_B > D1_C > D1_A 순으로 본다. D1_A는 계획서 정리에 가장 가까워서 첫 후보로 두었지만, 이미 알려져 있을 위험이 가장 크다. 증명 난이도는 D1_C가 가장 낮고 D1_B가 가장 높다.

D1_B의 1/n 수렴 추측은 증명이 안 될 수 있다. 그 경우에도 구조 정리와 유한 열거 상계 부분은 독립적으로 성립한다.


후보마다 다음을 따진다.
- 개연성: 트랙 A 후보면 효과가 있을 근거(양자 방법이면 양자 접근의 근거와, 같은 문제를 고전적으로 쉽게 흉내 낼 수 있는지), 트랙 B 후보면 속도·메모리 개선의 근거와 정확도를 지킬 수 있는지, 트랙 C 후보면 정리가 참일 개연성과 의미
- SoTA Baselines 대비 차별성, Known Approaches와 겹치는지, Methodological Pitfalls에 지적된 함정(이미 비판받은 설정이나 비현실적 가정)을 그대로 밟지 않는지
- 실패 위험과 파일럿으로 확인할 수 있는지. kill_if와 이를 시험할 반증 대조군이 구체적이고 실제로 잴 수 있는지
- 지난 실행에서 버려진 것과 같은 아이디어인지. 같다면 그때의 이유를 피하는 방법이 있는지

그리고 판정을 하나 고른다.
- accept: 이대로 파일럿에 올릴 만하다
- revise: 고치면 쓸 만하다. 무엇을 어떻게 고쳐야 하는지 request에 구체적으로 적는다
- reject: 고쳐도 가망이 없다
이번이 마지막 판정이다. revise는 쓸 수 없다. 완벽하지 않아도 지금 내용으로 accept나 reject를 정한다.

출력 끝에 아래 형식의 ```json 블록을 하나 둔다. 모든 후보를 빠짐없이 넣는다.
```json
{"verdicts": [{"id": "D1_A", "verdict": "accept|revise|reject", "reason": "한두 줄", "request": "revise일 때만"}]}
```


## 너의 답

**D1_B만 파일럿 채택.** 평균·분산·구간을 고정한 유한 차원에서 연속 완화의 정수 중복도 손실을 직접 다룬다.

- **D1_A — reject.** 유한 차원 공식과 끝점 배치는 Binding·Hoskins·Ponzo의 부록에 이미 나온다. 오차 항등식은 기준선으로 쓸 수 있다. 다만 내부 평균 \(\mu\)를 고정하고 두 고유값을 \(\mu\pm\varepsilon\)로 두면 \(G\to0\)인 동안 \(G_n^A\)는 양의 상수라서, \(G_n^A/G\)는 고정 차원에서도 발산한다. 제안한 파일럿은 이 비율을 측정하지 않는다. [Binding·Hoskins·Ponzo, 부록](https://doi.org/10.4153/CMB-1972-011-6)
- **D1_B — accept.** 서로 다른 내부값 \(a<b\)가 있으면 해당 면에서 두 등식 제약의 기울기가 독립이다. 따라서 반복된 \(a\)를 서로 반대 방향으로 움직이는 접벡터에 이차 조건을 적용할 수 있다. 또 \(\psi(x)=(x-a)(x-b)/(abx)\)이므로 \(M>b\)에서 \(\psi(M)>0\)이고 상단 경계의 필요조건과 모순된다. 내부값이 한 종류인 퇴화 사례까지 포함한 구조 정리가 채택 근거다. 확인한 Sao 원문은 유한 차원 문제를 정의하고 연속 완화의 닫힌식을 제시한다. Rodin의 유한 최적해 복귀는 \(\mu-\sqrt{(n-1)v}>0\)이고 해당 배치가 구간에 들어가는 경우에 한정된다. [Sao 원문](https://arxiv.org/html/2601.12612v1#S7.SS2), [Rodin 원문](https://arxiv.org/pdf/1409.0162)
- **D1_C — reject.** 대칭 상계와 비율 보장은 성립하지만, 유한 차원 정확 상계는 \(z_j=1-y_j/\mu^2\)로 치환하면 D1_A와 같은 기존 곱 최소화 문제가 된다. 제안한 하한의 등호 조건도 홀수 차원에서 틀린다. \(s=\lfloor n/2\rfloor>0\)이면 정확한 하한은 \(-\frac{s}{n}\log(1-\frac{nv}{2s\mu^2})\)이고, 홀수 차원에서 \(v>0\)이면 제안한 하한보다 엄격히 크다. \(B_{\rm sym}=B_v\)에는 \(v=0\)도 포함된다. 이를 바로잡아도 독립 파일럿의 차별성은 약하다. [Binding·Hoskins·Ponzo, 부록](https://doi.org/10.4153/CMB-1972-011-6)

D1_B의 반증 판정에는 구간·평균·분산을 만족하는 스펙트럼이 허용오차를 넘어 \(B_n\)을 초과해야 한다. SLSQP에서 후보 족 밖의 모양이 나온 사실만으로는 전역 최적성 반례가 되지 않는다. 정수 중복도 등호, 반정수 중복도와 \(b\approx M\), 특이 극한, 전형 표본을 포함하고, 차원을 두 배로 늘릴 때 \(B_n/G\)의 표본 최댓값을 직접 기록해야 한다. \(G=0\)에서는 등호를 검사한다. 유한 구간에서 \(n(B_v-B_n)\)이 연속 증가하는 것만으로는 수렴률 추측을 기각할 수 없다.

판정은 수식 검토와 원문 대조에 근거한다. 수치 파일럿은 실행하지 않았다.

```json
{"verdicts":[{"id":"D1_A","verdict":"reject","reason":"유한 차원 정확 상계가 기존 문헌에 있으며, 거의 상수인 스펙트럼에서 상계 대 실제값 비율이 발산한다."},{"id":"D1_B","verdict":"accept","reason":"경계 부호와 이차 조건으로 유한 차원 극값 구조를 뒷받침한다. Rodin 극한은 조건부이며 수렴률은 별도 검증이 필요하다."},{"id":"D1_C","verdict":"reject","reason":"정확 상계는 기존 곱 최소화 정리의 직접 적용이고, 홀수 차원의 하한 등호 조건이 틀린다."}]}
```

