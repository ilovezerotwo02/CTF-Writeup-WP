import sys, re
sys.path.insert(0,".")
from client import Client
c=Client()
for p in ["/static/img/badge_2026.png","/static/img/badge_06.png","/static/img/banner.jpg"]:
    st,h,b=c.get(p)
    print(p, st, len(b))
    open("dl_"+p.split("/")[-1],"wb").write(b)
    # scan for printable ascii strings
    s=set()
    for m in re.finditer(rb"[ -~]{6,}", b):
        s.add(m.group().decode())
    out=[x for x in sorted(s) if not x.startswith("http")][:40]
    print("  strings:", out[:40])
    print("  tail:", b[-64:])
