import sys, json
sys.path.insert(0,".")
from client import Client
c=Client()
for p in ["/","/login","/healthz","/static/css/style.css","/static/favicon.svg"]:
    st,h,b=c.req(p)
    print("=== ",p,st)
    for k,v in h.items(): print("   ",k,":",v)
