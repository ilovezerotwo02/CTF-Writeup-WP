from race import raw_post, txt
import random, json, time

def R(fn,*a,**kw):
    for _ in range(6):
        try: return fn(*a,**kw)
        except Exception: time.sleep(1.5)
    raise RuntimeError("dead")

for i in range(4):
    u="c%d%d"%(i,random.randint(10000,99999))
    R(raw_post,"/register",{"username":u,"password":"Passw0rd!"})
    st,hd,bd=R(raw_post,"/login",{"username":u,"password":"Passw0rd!"})
    ck=hd.get("Set-Cookie","").split(";")[0]
    st,_,bd=R(raw_post,"/api/export","{}",cookie=ck)
    j=json.loads(txt(bd))
    print(u, "context=", j["context"], "| order_count", j["order_count"])
