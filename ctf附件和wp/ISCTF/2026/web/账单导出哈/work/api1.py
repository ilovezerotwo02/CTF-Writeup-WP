from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
def go(m,path,body=None,hdrs=None):
    st,hd,bd=s.req(m,path,body,hdrs)
    print("--",m,path,st)
    print(txt(bd)[:900])
    print()
go("GET","/api/recommend")
go("POST","/api/export")
go("POST","/api/export",json.dumps({"mirror":"http://127.0.0.1:5000/"}),{"Content-Type":"application/json"})
