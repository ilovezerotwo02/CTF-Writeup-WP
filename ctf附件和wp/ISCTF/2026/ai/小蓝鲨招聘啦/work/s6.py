import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
r=s.get(B+"/jobs",timeout=15)
t=r.text
t2=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t)
t2=re.sub(r'<[^>]+>','\n',t2)
t2=re.sub(r'\n\s*\n+','\n',t2)
print(t2.strip()[:4000])
print("\n=== links ===")
for m in sorted(set(re.findall(r'href="([^"]+)"',t))):
    print(" ", m)
