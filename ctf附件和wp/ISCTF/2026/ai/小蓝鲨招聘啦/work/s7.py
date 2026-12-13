import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
def dump(path, n=3000):
    r=s.get(B+path,timeout=15)
    t=r.text
    t2=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t)
    t2=re.sub(r'<[^>]+>','\n',t2)
    t2=re.sub(r'\n\s*\n+','\n',t2)
    print("="*25, path, r.status_code, "="*25)
    print(t2.strip()[:n])
    print("--- forms/links ---")
    for f in re.findall(r'<form[^>]*>',t): print("  F:",f)
    for i in re.findall(r'<(?:input|textarea|select)[^>]*>',t): print("  I:",i)
    for a in sorted(set(re.findall(r'href="([^"]+)"',t))): print("  L:",a)
dump("/jobs/llm-red-team")
dump("/profile")
