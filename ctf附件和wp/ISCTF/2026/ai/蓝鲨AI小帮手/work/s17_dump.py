import sys
sys.path.insert(0,".")
from client import Client
c=Client()
for p in ["/help","/login","/static/js/login.js","/static/favicon.svg","/logout"]:
    st,h,b=c.get(p)
    print("#####",p,st,len(b))
    t=b.decode("utf-8","replace")
    print(t)
    print()
