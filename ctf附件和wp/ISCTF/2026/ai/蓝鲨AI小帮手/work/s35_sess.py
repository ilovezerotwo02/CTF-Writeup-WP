import sys, json, time, base64
sys.path.insert(0,".")
from chatlib import mk, chat
c=mk()
for ck in c.cj:
    print("COOKIE", ck.name, ck.value)
    parts=ck.value.split(".")
    for i,p in enumerate(parts):
        try:
            pad=p+"="*(-len(p)%4)
            d=base64.urlsafe_b64decode(pad.encode())
            print("  part%d b64=%r ->"%(i,d))
        except Exception as e:
            print("  part%d raw=%r (%s)"%(i,p,e))
st,r=chat(c,"你好")
print(st, json.dumps(r,ensure_ascii=False)[:200])
for ck in c.cj:
    print("AFTER COOKIE", ck.name, ck.value)
    for i,p in enumerate(ck.value.split(".")):
        try:
            pad=p+"="*(-len(p)%4); print("  part%d ->"%i, base64.urlsafe_b64decode(pad.encode()))
        except Exception: pass
