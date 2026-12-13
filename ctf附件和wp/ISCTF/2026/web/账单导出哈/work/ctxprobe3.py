from race import raw_post, raw_get, txt
import json, time
def R(fn,*a,**kw):
    last=None
    for _ in range(8):
        try: return fn(*a,**kw)
        except Exception as e: last=e; time.sleep(2.5)
    raise RuntimeError(str(last))
for u,p in [("admin","123456"),("fresh_28284","Passw0rd!"),("c014180","Passw0rd!")]:
    st,hd,bd=R(raw_post,"/login",{"username":u,"password":p})
    ck=hd.get("Set-Cookie","").split(";")[0]
    st,_,bd=R(raw_post,"/api/export","{}",cookie=ck)
    j=json.loads(txt(bd))
    print("%-12s login=%s context=%s" % (u, st, j["context"]))
