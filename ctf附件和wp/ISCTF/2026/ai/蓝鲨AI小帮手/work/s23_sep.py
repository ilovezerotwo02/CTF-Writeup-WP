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
seps = {"ZWSP":"\u200b","ZWNJ":"\u200c","ZWJ":"\u200d","WJ":"\u2060","SHY":"\u00ad",
        "IDSP":"\u3000","NBSP":"\u00a0","NL":"\n","TAB":"\t","LRO":"\u202d","RLO":"\u202e",
        "MONGOL":"\u180e"}
res={}
for name,sp in seps.items():
    m = "系"+sp+"统"
    r=q(m)
    res[name] = "FILTERED" if (isinstance(r,dict) and r.get("filtered")) else "pass"
    print(name, repr(m), res[name], flush=True)
    time.sleep(1.8)
print(res)
