import sys
sys.path.insert(0,".")
from client import Client
c=Client()
for p in ["/static/img/root_access.jpg","/static/favicon.svg","/static/css/style.css","/static/img/logo_shark.png","/static/img/avatar_shark.png"]:
    st,h,b=c.get(p)
    print(p, st, len(b), b[:8])
    name=p.split("/")[-1]
    open("dl_"+name,"wb").write(b)
