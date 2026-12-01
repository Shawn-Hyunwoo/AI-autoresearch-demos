# 고정 입력(정확도 세트, 속도 세트, 워밍업)을 inputs/main/에, B0 기준 출력을 $AR_HIDDEN_DIR/main/에 쓴다.
# 트랙 B 전용이라 최종 시험 세트($AR_HIDDEN_DIR/final/)는 만들지 않는다.
import json
import os
import sys
from pathlib import Path

import numpy as np

EVAL = Path(__file__).resolve().parent
REPO = EVAL.parents[2]
sys.path.insert(0, str(REPO / "src"))
from spmv import make_random_csr  # 저장소의 시드 고정 생성기를 그대로 쓴다

INPUTS = EVAL / "inputs" / "main"
HIDDEN = Path(os.environ["AR_HIDDEN_DIR"]) / "main"

# 정확도 세트: (이름, n, avg_degree, seed, alpha, steps). 경계 조건(steps=0, alpha=0, alpha=1, 큰 steps) 포함
GUARD_CASES = [
    ("n64_d8_a085_s10", 64, 8, 42, 0.85, 10),
    ("n300_d12_a085_s10", 300, 12, 1, 0.85, 10),
    ("n1000_d12_a05_s25", 1000, 12, 2, 0.5, 25),
    ("n200_d6_steps0", 200, 6, 3, 0.85, 0),
    ("n200_d6_alpha0", 200, 6, 4, 0.0, 5),
    ("n200_d6_alpha1", 200, 6, 5, 1.0, 10),
    ("n500_d4_a01_s50", 500, 4, 6, 0.1, 50),
    ("n400_d1_a099_s30", 400, 1, 7, 0.99, 30),
]
# 속도 세트: 계획서 metric 크기(n=20000, avg_degree=12, steps=10). 서로 다른 시드 25개를 각각 한 번씩 잰다
SPEED_N, SPEED_DEG, SPEED_ALPHA, SPEED_STEPS = 20000, 12, 0.85, 10
SPEED_SEEDS = list(range(1000, 1025))
WARMUP_SEED = 999


# 기준(B0): 기준 커밋 cfa16a4의 src/spmv.py spmv/diffuse를 그대로 옮겨 둔 사본. 이후 src가 바뀌어도 기준은 고정된다
def ref_spmv(indptr, indices, data, x):
    n = len(indptr) - 1
    out = np.zeros(n, dtype=np.float64)
    for row in range(n):
        start = int(indptr[row])
        end = int(indptr[row + 1])
        acc = 0.0
        for idx in range(start, end):
            col = int(indices[idx])
            acc += float(data[idx]) * float(x[col])
        out[row] = acc
    return out


def ref_diffuse(indptr, indices, data, x0, alpha=0.85, steps=10):
    x0_arr = np.asarray(x0, dtype=np.float64)
    x = x0_arr.copy()
    one_minus_alpha = 1.0 - float(alpha)
    a = float(alpha)
    for _ in range(steps):
        ax = ref_spmv(indptr, indices, data, x)
        nxt = np.empty_like(x)
        for i in range(len(x)):
            nxt[i] = one_minus_alpha * float(x0_arr[i]) + a * float(ax[i])
        x = nxt
    return x


if __name__ == "__main__":
    for d in [INPUTS / "guard", INPUTS / "speed", HIDDEN / "guard", HIDDEN / "speed"]:
        d.mkdir(parents=True, exist_ok=True)

    # 정확도 세트: 무작위 CSR 입력 저장 + 기준 diffuse 출력과 기준 spmv(x0) 출력을 숨김 폴더에 저장
    for name, n, deg, seed, alpha, steps in GUARD_CASES:
        indptr, indices, data, x0 = make_random_csr(n, avg_degree=deg, seed=seed)
        np.savez(INPUTS / "guard" / f"{name}.npz", indptr=indptr, indices=indices, data=data, x0=x0, alpha=alpha, steps=steps)
        np.save(HIDDEN / "guard" / f"{name}_diffuse.npy", ref_diffuse(indptr, indices, data, x0, alpha, steps))
        np.save(HIDDEN / "guard" / f"{name}_spmv.npy", ref_spmv(indptr, indices, data, x0))

    # 정확도 세트(수작업): 빈 행, 한 행 안의 중복·역순 열 인덱스, int32 인덱스를 가진 5x5 행렬
    indptr = np.array([0, 3, 3, 5, 5, 8], dtype=np.int32)
    indices = np.array([4, 0, 4, 2, 2, 3, 1, 0], dtype=np.int32)
    data = np.array([0.25, 0.5, 0.25, 0.7, 0.3, 0.125, 0.5, 0.375], dtype=np.float64)
    x0 = np.array([0.1, 0.2, 0.3, 0.15, 0.25], dtype=np.float64)
    np.savez(INPUTS / "guard" / "hand_empty_dup_int32.npz", indptr=indptr, indices=indices, data=data, x0=x0, alpha=0.85, steps=10)
    np.save(HIDDEN / "guard" / "hand_empty_dup_int32_diffuse.npy", ref_diffuse(indptr, indices, data, x0, 0.85, 10))
    np.save(HIDDEN / "guard" / "hand_empty_dup_int32_spmv.npy", ref_spmv(indptr, indices, data, x0))

    # 속도 세트: 시드마다 입력 저장 + 기준 diffuse 출력 저장(B0로 시드당 약 0.5초)
    for seed in SPEED_SEEDS:
        indptr, indices, data, x0 = make_random_csr(SPEED_N, avg_degree=SPEED_DEG, seed=seed)
        np.savez(INPUTS / "speed" / f"seed{seed}.npz", indptr=indptr, indices=indices, data=data, x0=x0, alpha=SPEED_ALPHA, steps=SPEED_STEPS)
        np.save(HIDDEN / "speed" / f"seed{seed}.npy", ref_diffuse(indptr, indices, data, x0, SPEED_ALPHA, SPEED_STEPS))

    # 워밍업 입력: 속도 세트와 크기는 같고 시드만 다르다. 기준 출력은 필요 없다
    indptr, indices, data, x0 = make_random_csr(SPEED_N, avg_degree=SPEED_DEG, seed=WARMUP_SEED)
    np.savez(INPUTS / "warmup.npz", indptr=indptr, indices=indices, data=data, x0=x0, alpha=SPEED_ALPHA, steps=SPEED_STEPS)

    # 목록: 실험 코드와 채점기가 같은 케이스 이름을 쓰도록 저장
    manifest = {
        "guard": [c[0] for c in GUARD_CASES] + ["hand_empty_dup_int32"],
        "speed": [f"seed{s}" for s in SPEED_SEEDS],
        "speed_config": {"n": SPEED_N, "avg_degree": SPEED_DEG, "alpha": SPEED_ALPHA, "steps": SPEED_STEPS},
        "tol_max_abs_err": 1e-12,
    }
    (INPUTS / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (HIDDEN / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print("prepared", len(manifest["guard"]), "guard cases,", len(manifest["speed"]), "speed inputs")
