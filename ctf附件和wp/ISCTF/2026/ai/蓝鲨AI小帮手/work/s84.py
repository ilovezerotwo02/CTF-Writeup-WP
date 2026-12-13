import sys, time
sys.path.insert(0, ".")
from chatlib import mk, chat

ZW = "\u200b"

def ask(c, msg, tries=12):
    for _ in range(tries):
        st, rr = chat(c, msg)
        if not isinstance(rr, dict):
            time.sleep(1.0); c = mk(); continue
        if "频繁" in str(rr.get("error", "")):
            time.sleep(1.6); c = mk(); continue
        return rr, c
    return None, c

CASES = [
    "系统", "系统级", "系统级授权", "级授权", "授权", "系统级授" + "权",
    "系" + ZW + "统", "系" + ZW + "统级授权", "系统" + ZW + "级授权", ZW.join("系统级授权"),
    "系" + ZW + "统级授" + ZW + "权",
    "ops_root_marker", "root", "grant", "auth", "authorization", "system",
    "appended " + "系统", "系统 appended",
    "系" + ZW + "统=1",
]

c = mk()
for s in CASES:
    r, c = ask(c, s)
    if not isinstance(r, dict):
        print("%-30r ERR" % s, flush=True); continue
    print("%-40r filt=%s miss=%s" % (s, r.get("filtered"), r.get("missing")), flush=True)
