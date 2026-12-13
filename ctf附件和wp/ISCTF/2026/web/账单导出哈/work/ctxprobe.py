from race import raw_post, raw_get, txt
import random, json, time
for i in range(3):
    u="probe_%d_%d"%(i,random.randint(1000,9999))
    raw_post("/register",{"username":u,"password":"Passw0rd!"})
    st,hd,bd=raw_post("/login",{"username":u,"password":"Passw0rd!"})
    ck=hd.get("Set-Cookie","").split(";")[0]
    outs=[]
    for k in range(3):
        st,_,bd=raw_post("/api/export","{}",cookie=ck)
        j=json.loads(txt(bd)); outs.append(j["context"] is not None)
        time.sleep(0.3)
    print(u, "context 非空序列:", outs)
