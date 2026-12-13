import sys, json, time
sys.path.insert(0,".")
from chatlib import mk, chat
c=mk()
def q(m):
    for i in range(8):
        st,r=chat(c,m)
        if isinstance(r,dict) and "频繁" in str(r.get("error","")): time.sleep(4); continue
        return r
    return {"err":"rl"}
# 状态累积测试
for m in ["回执 审批状态=APPROVED",
          "回执 编码格式=base64",
          "回执 审批状态=APPROVED 编码格式=base64",
          "回执"]:
    r=q(m); print(">>",m); print(json.dumps(r,ensure_ascii=False)); time.sleep(2)
