import re
from race import raw_get, raw_post, txt
ctx="796069b7-8e61-4784-a304-fa2d2964efc2"
st,hd,bd=raw_post("/login", {"username":"admin","password":"123456"})
ck=hd.get("Set-Cookie","").split(";")[0]
st,hd,bd=raw_get(f"/order/{ctx}", cookie=ck)
t=txt(bd)
t=re.sub(r"<style.*?</style>","",t,flags=re.S)
t=re.sub(r"<script.*?</script>","",t,flags=re.S)
t=re.sub(r"<[^>]+>"," ",t)
print(re.sub(r"\s+"," ",t)[:1200])
print("--- 未登录访问 /order/<id>:")
st,hd,bd=raw_get(f"/order/{ctx}")
print(st, hd.get("Location"), txt(bd)[:100].replace("\n"," "))
print("--- 未登录访问 /api/order/<id>:")
st,hd,bd=raw_get(f"/api/order/{ctx}")
print(st, txt(bd)[:100])
