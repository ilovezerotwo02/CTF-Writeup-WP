import sys,re,json,time
sys.path.insert(0,".")
from client import Client
c=Client()
st,b=c.text("/login"); open("page_login.html","w",encoding="utf-8").write(b); print("login",st,len(b))
t=re.sub(r"<script.*?</script>","",b,flags=re.S); t=re.sub(r"<style.*?</style>","",t,flags=re.S)
t=re.sub(r"<[^>]+>","\n",t); print("\n".join(l.strip() for l in t.split("\n") if l.strip()))
print("--- comments ---")
for m in re.findall(r"<!--.*?-->",b,flags=re.S): print(m)
st,h,b2=c.req("/nope-404"); t2=b2.decode("utf-8","replace"); open("page_404.html","w",encoding="utf-8").write(t2)
t=re.sub(r"<[^>]+>","\n",t2); print("=== 404",st); print("\n".join(l.strip() for l in t.split("\n") if l.strip()))
