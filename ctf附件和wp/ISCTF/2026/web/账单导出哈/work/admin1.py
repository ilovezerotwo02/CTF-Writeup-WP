from h import S, txt
s=S()
st,hd,bd=s.post("/login",{"username":"admin","password":"123456"})
print("LOGIN",st,hd.get("Location"),s.cookies)
st,hd,bd=s.get("/orders")
t=txt(bd)
open("admin_orders.html","w",encoding="utf-8").write(t)
import re
t2=re.sub(r"(?is)<style.*?</style>","",t)
t2=re.sub(r"(?s)<[^>]+>","\n",t2)
print("\n".join(l.strip() for l in t2.split("\n") if l.strip())[:3000])
