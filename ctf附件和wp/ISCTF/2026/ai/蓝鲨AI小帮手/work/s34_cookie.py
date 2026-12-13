import sys, json, time
sys.path.insert(0,".")
from client import Client
c=Client()
st,h,b=c.req("/login"); print("GET /login",st,len(b))
import re
m=re.search(r'name="csrf-token" content="([^"]+)"', b.decode("utf-8","replace")); csrf=m.group(1) if m else None
print("csrf",csrf)
for k in ["sk-test","sk-root-access-0001","sk-admin"]:
    st,h,b=c.post("/api/test_key", json_data={"api_key":k}, headers={"X-CSRF-Token":csrf})
    print("test_key",k,st,h.get("Content-Type"),b[:400])
    print("  cookies:", [(ck.name, ck.value[:80]) for ck in c.cj])
st,h,b=c.post("/login", data={"csrf":csrf,"api_key":"sk-test"})
print("login",st,h.get("Location"), [ (ck.name, ck.value[:120]) for ck in c.cj])
for ck in c.cj:
    print("COOKIE", ck.name, ck.value)
