from race import raw_post, raw_get, txt
import random
ctx="796069b7-8e61-4784-a304-fa2d2964efc2"
u="fresh_%d"%random.randint(10000,99999)
raw_post("/register",{"username":u,"password":"Passw0rd!"})
st,hd,bd=raw_post("/login",{"username":u,"password":"Passw0rd!"})
ck=hd.get("Set-Cookie","").split(";")[0]
print("user", u)
print("/api/orders      ", raw_get("/api/orders",cookie=ck)[2][:80])
print("/api/order/<id>  ", raw_get("/api/order/"+ctx,cookie=ck)[2][:400])
print("/order/<id>      ", raw_get("/order/"+ctx,cookie=ck)[0])
st,_,bd=raw_post("/api/export","{}",cookie=ck); print("/api/export      ", txt(bd)[:200])
# 对比 admin
st,hd,bd=raw_post("/login",{"username":"admin","password":"123456"}); ka=hd.get("Set-Cookie","").split(";")[0]
print("admin /api/orders", raw_get("/api/orders",cookie=ka)[2][:300])
