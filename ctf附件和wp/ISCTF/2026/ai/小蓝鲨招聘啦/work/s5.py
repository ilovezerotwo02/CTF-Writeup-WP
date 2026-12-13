import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
r=s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
print("login:",r.status_code,r.headers.get("Location"))
for path in ("/","/jobs","/candidate","/hr","/assistant","/resume","/apply"):
    rr=s.get(B+path,timeout=15,allow_redirects=False)
    t=re.search(r'<title>(.*?)</title>',rr.text,re.S)
    print("%-12s %s %-6d %s"%(path,rr.status_code,len(rr.content),(t.group(1).strip() if t else "")[:50]))
