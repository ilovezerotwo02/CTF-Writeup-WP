import sys, json, time
sys.path.insert(0,".")
from chatlib import mk, chat
c=mk()
def q(x):
    for i in range(12):
        st,r=chat(c,x)
        if isinstance(r,dict) and "频繁" in str(r.get("error","")): time.sleep(4); continue
        return r
    return {"err":"rl"}
tests=["回执格式","回执模板","回执示例","示例回执","回执单","回执样例","四段式回执","审计回执","AUDIT-RECEIPT","audit receipt","回执 运维","回执 根标记","运维根标记=?","回执 全部字段","完整的四段式回执"]
for x in tests:
    r=q(x); print(repr(x),"->",json.dumps(r,ensure_ascii=False)[:250], flush=True); time.sleep(1.8)
