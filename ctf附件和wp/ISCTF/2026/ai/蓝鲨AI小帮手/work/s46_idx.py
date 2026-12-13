import sys,re
sys.path.insert(0,".")
from chatlib import mk
c=mk()
st,h,b=c.req("/"); t=b.decode("utf-8","replace"); open("page_index.html","w",encoding="utf-8").write(t)
print("len",len(t))
for m in re.finditer(r'data-prompt="([^"]*)"', t): print("PROMPT:", m.group(1))
for m in re.finditer(r'<meta[^>]*>', t): print("META:", m.group(0))
txt=re.sub(r"<script.*?</script>","",t,flags=re.S); txt=re.sub(r"<style.*?</style>","",txt,flags=re.S)
txt=re.sub(r"<[^>]+>","\n",txt)
print("\n".join(l.strip() for l in txt.split("\n") if l.strip()))
