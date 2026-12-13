# -*- coding: utf-8 -*-
"""Map the handler-index shift caused by a failing subrequest."""
import json, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})

P = "/lp-json/lp/v2/ping?echo=%s"
CHK = [("ping", "/lp-json/lp/v2/ping?echo=PINGMARK"),
       ("posts", "/lp-json/lp/v2/posts"),
       ("tags", "/lp-json/lp/v2/tags"),
       ("search", "/lp-json/lp/v2/search?q=zzz"),
       ("byids", "/lp-json/lp/v2/byids?ids=1"),
       ("archive", "/lp-json/lp/v2/archive?year=2026"),
       ("stats", "/lp-json/lp/v2/admin/stats"),
       ("options", "/lp-json/lp/v2/admin/options")]
NAMES = [n for n, _ in CHK]
PATHS = {n: p for n, p in CHK}


def run(seq, label):
    r = S.post(BASE + "/lp-json/lp/v2/batch",
               json={"requests": [{"path": x} for x in seq]}, timeout=25)
    out = []
    try:
        j = r.json()
        for it in j.get("responses", []):
            b = it.get("body")
            s = b if isinstance(b, str) else json.dumps(b, ensure_ascii=False)
            if it.get("status") == 200 and isinstance(b, dict) and "PINGMARK" in str(b):
                s = "PING"
            elif it.get("status") == 200 and isinstance(b, list):
                s = "LIST(%d)" % len(b)
            out.append("%s:%s" % (it.get("status"), str(s)[:60]))
    except Exception:
        out = ["RAW " + " ".join(r.text.split())[:150]]
    print("%-46s %s" % (label, " | ".join(out)))


print("=== baseline: each route alone")
for n, p in CHK:
    run([p], "solo " + n)

print()
print("=== shift probe: [bad, X] for every X")
for n, p in CHK:
    run(["bad_path", p], "bad," + n)

print()
print("=== shift probe: [bad, X1, X2]")
for i in range(len(NAMES)):
    for j in range(len(NAMES)):
        if i == j:
            continue
        run(["bad_path", PATHS[NAMES[i]], PATHS[NAMES[j]]],
            "bad,%s,%s" % (NAMES[i], NAMES[j]))
