from race import raw_post, raw_get, txt
import random, json
u="fresh_%d"%random.randint(1000,9999)
raw_post("/register",{"username":u,"password":"Passw0rd!"})
st,hd,bd=raw_post("/login",{"username":u,"password":"Passw0rd!"})
ck=hd.get("Set-Cookie","").split(";")[0]
print("cookie", ck[:50])
st,hd,bd=raw_post("/api/export","{}",cookie=ck)
print("export status", st, txt(bd)[:300])
