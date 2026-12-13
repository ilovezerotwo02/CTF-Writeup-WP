from race import raw_post, raw_get, txt
import threading, json, collections
# 两个账号
def cookie_for(u,p):
    st,hd,bd=raw_post("/login", {"username":u,"password":p})
    return hd.get("Set-Cookie","").split(";")[0]
c_all = cookie_for("admin","123456")
c_me  = cookie_for(*open("cred.txt").read().split())
print("cookies", c_all, "|", c_me)

results=collections.Counter()
lock=threading.Lock()
def worker(ck, n):
    for _ in range(n):
        st,hd,bd=raw_post("/api/export", "{}", cookie=ck)
        try: j=json.loads(txt(bd))
        except: j={}
        with lock:
            results[(ck[:20], j.get("user"), j.get("order_count"), j.get("context","")[:12])]+=1

ts=[threading.Thread(target=worker,args=(c_all,8)), threading.Thread(target=worker,args=(c_me,8))]
[t.start() for t in ts]; [t.join() for t in ts]
for k,v in results.items(): print(v, k)
