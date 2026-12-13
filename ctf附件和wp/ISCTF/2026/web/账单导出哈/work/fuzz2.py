from race import raw_get, raw_post, txt
import threading, queue, collections

words = """order orders bill bills invoice invoices export exports download downloads file files report reports
sync mirror cloud webhook callback check checks verify validate audit safe security status info detail details
api admin flag flags secret internal debug test dev user users account accounts balance amount total
context uuid token key config setting settings profile me whoami search query list get fetch load
render renderer pdf html print template templates preview view share link s3 oss upload bucket
history records record log logs data db database dump backup""".split()

prefixes = ["/api/", "/", "/internal/"]
paths = []
for p in prefixes:
    for w in words:
        paths.append(p+w)
ctx="796069b7-8e61-4784-a304-fa2d2964efc2"
paths += [f"/api/order/{ctx}", f"/api/orders/{ctx}", f"/order/{ctx}", f"/api/export/{ctx}", f"/api/context/{ctx}", f"/api/bill/{ctx}"]

q=queue.Queue()
for p in paths: q.put(p)
hits={}
lock=threading.Lock()
def w():
    while True:
        try: p=q.get_nowait()
        except: return
        try:
            st,hd,bd=raw_get(p)
        except Exception as e:
            continue
        if st!=404:
            with lock: hits[p]=(st, txt(bd)[:200].replace("\n"," "))
for _ in range(24): threading.Thread(target=w,daemon=True).start()
import time
for _ in range(120):
    if q.empty(): break
    time.sleep(1)
time.sleep(3)
for k,v in sorted(hits.items()): print(k, v)
print("total paths", len(paths))
