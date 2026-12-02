# 채점 게이트 자기 점검: (a) 작은 실제 실행 결과는 guard를 통과하고 (b) 빈 파일, NaN, 예산 불일치 결과는 guard 실패여야 한다.
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CLAIMS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]

def judge(rdir, cid):  # 제어기처럼 <result_dir>/<id> 폴더를 claim_dir로 넘긴다
    p = subprocess.run([sys.executable, os.path.join(HERE, "metrics.py"), os.path.join(rdir, cid), cid], capture_output=True, text=True)
    return json.loads(p.stdout.strip().splitlines()[-1])

fails = []
tmp = tempfile.mkdtemp()
# (a) 온전한 결과: d=400(m/3 <= d), 3회 반복의 실제 실행 결과는 모든 주장에서 guard_pass=True
good = os.path.join(tmp, "good")
subprocess.run([sys.executable, os.path.join(REPO, "src", "hutchpp_synthetic.py"), os.path.join(HERE, "inputs", "main", "config.json"), good, "400", "3"],
               check=True, capture_output=True, env={**os.environ, "AR_SEED": "0"})
fails += [f"(a) {c} 기각됨: {judge(good, c)['guard_reason']}" for c in CLAIMS if not judge(good, c)["guard_pass"]]
# (b1) 빈 파일: result.json이 비어 있으면 guard 실패
bad = os.path.join(tmp, "empty"); shutil.copytree(good, bad); open(os.path.join(bad, "C2", "result.json"), "w").close()
fails += ["(b1) 빈 파일 통과됨"] if judge(bad, "C2")["guard_pass"] else []
# (b2) 파일 없음: 주장 폴더가 없으면 guard 실패
shutil.rmtree(os.path.join(bad, "C3"))
fails += ["(b2) 없는 파일 통과됨"] if judge(bad, "C3")["guard_pass"] else []
# (b3) NaN: 중앙값 하나를 NaN으로 바꾸면 guard 실패
res = json.load(open(os.path.join(good, "C4", "result.json")))
res["median"]["hutchpp"]["1.0"][2] = float("nan")
bad = os.path.join(tmp, "nan"); os.makedirs(os.path.join(bad, "C4")); json.dump(res, open(os.path.join(bad, "C4", "result.json"), "w"))
fails += ["(b3) NaN 통과됨"] if judge(bad, "C4")["guard_pass"] else []
# (b4) 질의 예산 불일치: 한 방법의 matvec 수를 m보다 크게 적으면 guard 실패
res = json.load(open(os.path.join(good, "C7", "result.json")))
res["matvecs"]["nahutchpp"]["2.0"][-1] += 4
bad = os.path.join(tmp, "budget"); os.makedirs(os.path.join(bad, "C7")); json.dump(res, open(os.path.join(bad, "C7", "result.json"), "w"))
fails += ["(b4) 예산 불일치 통과됨"] if judge(bad, "C7")["guard_pass"] else []
shutil.rmtree(tmp)
print("\n".join(fails) if fails else "test_gate: 모두 통과")
sys.exit(1 if fails else 0)
