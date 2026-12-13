from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
for m2 in ["http://example.com/","http://www.baidu.com/","https://example.com/","http://1.1.1.1/","http://93.184.215.14/"]:
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":m2}),{"Content-Type":"application/json"})
    print(m2, st, txt(bd)[:600]); print()
