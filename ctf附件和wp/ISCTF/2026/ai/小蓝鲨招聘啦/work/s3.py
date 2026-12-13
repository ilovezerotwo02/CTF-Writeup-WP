import requests, re, random, string, time
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
p=s.get(B+"/login",timeout=15).text
csrf=re.search(r'name="csrf_token" value="([^"]+)"',p)
print("csrf field:", bool(csrf))
if not csrf:
    print(p[:1200])
else:
    key="sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))
    r=s.post(B+"/login",data={"csrf_token":csrf.group(1),"api_key":key},timeout=15,allow_redirects=False)
    print("login:",r.status_code,r.headers.get("Location"))
    for path in ("/","/jobs","/candidate","/hr","/assistant"):
        rr=s.get(B+path,timeout=15,allow_redirects=False)
        t=re.search(r'<title>(.*?)</title>',rr.text,re.S)
        print("%-12s %s %-6d %s"%(path,rr.status_code,len(rr.content),(t.group(1).strip() if t else "")[:50]))
