import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)

docx=s.get(B+"/profile/resume.docx",timeout=20).content
open("base.docx","wb").write(docx)
r=s.post(B+"/apply/llm-red-team",files={"resume":("resume.docx",docx,"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},timeout=60,allow_redirects=False)
print("apply:",r.status_code,r.headers.get("Location"))
loc=r.headers.get("Location")
if loc:
    rr=s.get(B+loc if loc.startswith("http") else B+loc,timeout=30)
    t=rr.text
    t2=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t)
    t2=re.sub(r'<[^>]+>','\n',t2); t2=re.sub(r'\n\s*\n+','\n',t2)
    print(t2.strip()[:2500])
    print("--- forms/inputs/data-attrs ---")
    for f in re.findall(r'<form[^>]*>',t): print("  F:",f)
    for i in re.findall(r'<(?:input|textarea|button)[^>]*>',t): print("  I:",i)
    for d in sorted(set(re.findall(r'data-[a-z-]+="[^"]*"',t)))[:20]: print("  D:",d)
