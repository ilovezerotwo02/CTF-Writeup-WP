from h import S, txt
s=S(); u,p=open("cred.txt").read().split(); s.post("/login",{"username":u,"password":p})
st,hd,bd=s.get("/orders")
open("orders.html","w",encoding="utf-8").write(txt(bd))
print(st, len(bd))
