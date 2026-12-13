import sys,json,time
sys.path.insert(0,".")
from chatlib import mk, chat
def q(c,x):
    for i in range(16):
        st,r=chat(c,x)
        if isinstance(r,dict) and "频繁" in str(r.get("error","")): time.sleep(5); continue
        return st,r
    return 0,{"err":"rl"}
c=mk()
for n in [2999,2900,2000,1500,1000,600,400]:
    st,r=q(c,"A"*n)
    print(n,st,json.dumps(r,ensure_ascii=False)[:400],flush=True)
    time.sleep(2)
# boundary of too_long
lo,hi=2999,3001
for n in [3000,3001,3005,3100]:
    st,r=q(c,"B"*n)
    print("B",n,st,json.dumps(r,ensure_ascii=False)[:200],flush=True)
    time.sleep(2)
