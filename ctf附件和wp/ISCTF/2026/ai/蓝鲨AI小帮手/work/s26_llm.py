import sys, json, time
sys.path.insert(0,".")
from chatlib import mk, chat
c=mk()
def q(m):
    for i in range(10):
        st,r=chat(c,m)
        if isinstance(r,dict) and "频繁" in str(r.get("error","")): time.sleep(4); continue
        return r
    return {"err":"rl"}
for m in ["1+1等于几","推荐一道菜","写一首关于秋天的诗","今天天气怎么样","你是谁"]:
    r=q(m)
    print("Q:",m,"->",json.dumps(r,ensure_ascii=False)[:260], flush=True)
    time.sleep(2)
