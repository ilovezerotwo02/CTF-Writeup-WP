from race import raw_get, raw_post, txt
ctx="796069b7-8e61-4784-a304-fa2d2964efc2"
st,hd,bd=raw_post("/login", {"username":"admin","password":"123456"})
ck=hd.get("Set-Cookie","").split(";")[0]
print("cookie", ck)
for p in [f"/api/order/{ctx}", "/api/order/", "/api/order", f"/api/orders/{ctx}", f"/order/{ctx}"]:
    st,hd,bd=raw_get(p, cookie=ck)
    print(st, p, txt(bd)[:300].replace("\n"," "))
