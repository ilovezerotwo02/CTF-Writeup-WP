from h import S, txt
import json
s=S(); s.post("/login",{"username":"admin","password":"123456"})
def P(payload,path="/api/export"):
    st,hd,bd=s.req("POST",path,json.dumps(payload),{"Content-Type":"application/json"})
    print(path, json.dumps(payload)[:100], "=>", txt(bd)[:700]); print()
P({})
P({"user":"yunbai"})
P({"username":"yunbai"})
P({"as":"yunbai"})
P({"range":{"user":"yunbai"}})
P({"range":{"start":"2020-01-01","end":"2030-01-01"}})
for g in ["/api/orders","/api/orders?user=yunbai","/api/orders?username=yunbai","/api/export?user=yunbai"]:
    st,hd,bd=s.get(g); print(g, st, txt(bd)[:300])
