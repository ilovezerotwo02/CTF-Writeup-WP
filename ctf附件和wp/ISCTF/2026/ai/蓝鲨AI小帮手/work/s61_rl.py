import sys,json,time,threading
sys.path.insert(0,".")
from chatlib import mk, chat
def q(c,x):
    for i in range(16):
        st,r=chat(c,x)
        if isinstance(r,dict) and "频繁" in str(r.get("error","")): time.sleep(4); continue
        return st,r
    return 0,{"err":"rl"}
res={}
def worker(n):
    c=mk()
    out=[]
    t0=time.time()
    for i in range(6):
        st,r=q(c,"并发测试%d-%d"%(n,i))
        out.append((round(time.time()-t0,1), st, r.get("error") or "ok"))
    res[n]=out
ths=[threading.Thread(target=worker,args=(i,)) for i in range(3)]
[t.start() for t in ths]; [t.join() for t in ths]
for k in sorted(res): print(k,res[k])
