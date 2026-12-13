import sys,json
sys.path.insert(0,".")
from chatlib import mk
c=mk()
st,h,b=c.req("/static/js/chat.js"); open("chat.js","wb").write(b); print("chat.js",st,len(b))
st,h,b=c.req("/help"); t=b.decode("utf-8","replace"); open("page_help.html","w",encoding="utf-8").write(t); print("help",st,len(t))
import re
txt=re.sub(r"<script.*?</script>","",t,flags=re.S)
txt=re.sub(r"<style.*?</style>","",txt,flags=re.S)
txt=re.sub(r"<[^>]+>","\n",txt)
lines=[l.strip() for l in txt.split("\n") if l.strip()]
print("\n".join(lines))
