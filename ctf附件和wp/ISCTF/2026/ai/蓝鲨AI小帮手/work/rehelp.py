import sys, time, re
sys.path.insert(0, ".")
from chatlib import mk
from client import Client

c = mk()
for p in ["/help", "/", "/login"]:
    st, body = c.text(p)
    print("=== %s %s len=%d" % (p, st, len(body)))
    txt = re.sub(r"<[^>]+>", " ", body)
    txt = re.sub(r"\s+", " ", txt)
    print(txt[:3000])
    print()
