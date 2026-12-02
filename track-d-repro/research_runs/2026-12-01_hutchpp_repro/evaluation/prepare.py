# 논문 6.1절 설정을 inputs/main/config.json 하나로 고정한다. 숨길 정답이 없으므로 AR_HIDDEN_DIR에는 쓰지 않는다.
import json
import os

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs", "main")
os.makedirs(out, exist_ok=True)

# 입력: d=5000, Λ_ii=i^-c, c∈{2,1.5,1,0.5}, 200회 반복 (논문 6.1절, 그림 1)
# Q(5000x5000, 200MB)는 저장하지 않고 q_seed로 실험 코드가 다시 만든다 (git에 큰 파일을 남기지 않기 위해)
# m 격자: 논문 10~1000 구간을 12의 배수로 잡아 m/3, m/4, m/2가 정수가 되게 한다 (논문에 격자·반올림 규칙 없음)
# NA-Hutch++ 상수: c1=c3=1/4, c2=1/2 (논문 3.1절)
cfg = {
    "d": 5000,
    "c_values": [2.0, 1.5, 1.0, 0.5],
    "trials": 200,
    "m_grid": [12, 24, 48, 96, 192, 384, 768, 1008],
    "na_constants": [0.25, 0.5, 0.25],
    "q_seed": 2010096490,
    "claims": ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"],
}
json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
print("wrote", os.path.join(out, "config.json"))
