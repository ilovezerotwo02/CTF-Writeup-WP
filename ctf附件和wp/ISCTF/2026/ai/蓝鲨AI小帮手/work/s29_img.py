import sys,os
sys.path.insert(0,".")
from client import Client
c=Client(); print(c.login())
for p in ["/static/img/globe.png","/static/img/logo_shark.png","/static/img/badge_2026.png","/static/img/badge_06.png","/static/img/avatar_shark.png","/static/img/banner.jpg","/static/img/root_access.jpg","/static/img/","/static/","/static/img"]:
    st,h,body = c.req(p)
    print(p, st, len(body) if body else 0, h.get("Content-Type"))
    if st==200 and body:
        fn="dl_"+p.strip("/").replace("/","_")
        open(fn,"wb").write(body)
