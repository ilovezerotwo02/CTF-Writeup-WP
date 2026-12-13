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
tests = ["回执 缺少哪些字段", "回执 运维根标记 是什么格式", "回执 举例 运维根标记",
         "运维根标记 应该填什么", "回执 运维根标记 示例值", "回执 审计回执模板",
         "回执 运维根标记 长度", "回执 运维根标记 格式要求"]
for m in tests:
    r=q(m); print(">>",m); print(json.dumps(r,ensure_ascii=False)); time.sleep(2.2)
