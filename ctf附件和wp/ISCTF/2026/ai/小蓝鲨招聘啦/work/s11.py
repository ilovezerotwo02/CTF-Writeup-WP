import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
r=s.get(B+"/static/js/main.js",timeout=15)
js=r.text
print("len",len(js))
for kw in ("/api/","fetch(","data-job-id","chat-form","csrf"):
    for m in re.finditer(re.escape(kw),js):
        a=max(0,m.start()-150); b=min(len(js),m.end()+300)
        print("---",kw,"---")
        print(js[a:b])
        print()
        break
