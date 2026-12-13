import requests, re
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
r=s.get(B+"/",timeout=15)
t=r.text
t2=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t)
t2=re.sub(r'<[^>]+>','\n',t2)
t2=re.sub(r'\n\s*\n+','\n',t2)
print(t2.strip())
print("\n=== links ===")
for m in set(re.findall(r'href="([^"]+)"',t)):
    print(" ", m)
