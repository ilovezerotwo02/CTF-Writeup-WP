import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
r=s.get(B+"/apply/llm-red-team",timeout=15)
t=r.text
t2=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t)
t2=re.sub(r'<[^>]+>','\n',t2)
t2=re.sub(r'\n\s*\n+','\n',t2)
print(r.status_code)
print(t2.strip()[:3000])
print("--- forms ---")
for f in re.findall(r'<form[^>]*>',t): print("  F:",f)
for i in re.findall(r'<(?:input|textarea|select)[^>]*>',t): print("  I:",i)
for a in sorted(set(re.findall(r'(?:href|action)="([^"]+)"',t))): print("  L:",a)
# 下载简历
for p in ("/profile/resume.docx","/profile/resume.pdf"):
    rr=s.get(B+p,timeout=20)
    print(p, rr.status_code, rr.headers.get("Content-Type"), len(rr.content))
    open(p.split("/")[-1],"wb").write(rr.content)
