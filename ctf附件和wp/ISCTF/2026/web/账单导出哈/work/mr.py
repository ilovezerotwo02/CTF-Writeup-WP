from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":"http://127.1:8081/health"}),{"Content-Type":"application/json"})
d=json.loads(txt(bd))
print(json.dumps(d, indent=2, ensure_ascii=False)[:2000])
st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":"http://127.1:8080/api/health"}),{"Content-Type":"application/json"})
print(json.dumps(json.loads(txt(bd)), indent=2, ensure_ascii=False)[:2000])
