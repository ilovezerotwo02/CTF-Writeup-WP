# -*- coding: utf-8 -*-
"""Precise identification of which handler runs at each response index."""
import json, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})

R = {
    "ping": "/lp-json/lp/v2/ping?echo=PMARK",
    "posts": "/lp-json/lp/v2/posts",
    "tags": "/lp-json/lp/v2/tags",
    "search": "/lp-json/lp/v2/search?q=zzz",
    "byids": "/lp-json/lp/v2/byids?ids=1",
    "archive": "/lp-json/lp/v2/archive?year=2026",
    "stats": "/lp-json/lp/v2/admin/stats",
    "options": "/lp-json/lp/v2/admin/options",
}


def ident(body, status):
    if status == 403:
        return "403"
    if status == 500:
        return "nohandler"
    if status == 400:
        return "parsefail"
    if status == 404:
        return "noroute"
    if isinstance(body, dict):
        if body.get("service") == "LitePress":
            return "ping(%s)" % body.get("message")
        return "dict:" + ",".join(sorted(body))[:40]
    if isinstance(body, list):
        if not body:
            return "LIST0"
        keys = ",".join(sorted(body[0]))
        return "LIST%d[%s]" % (len(body), keys)
    return str(body)[:40]


def run(seq, label=""):
    r = S.post(BASE + "/lp-json/lp/v2/batch",
               json={"requests": [{"path": x} for x in seq]}, timeout=25)
    try:
        j = r.json()
    except Exception:
        print(label, "RAW", " ".join(r.text.split())[:200])
        return []
    ids = []
    for it in j.get("responses", []):
        ids.append(ident(it.get("body"), it.get("status")))
    print("%-40s %s" % (label, "   ".join(ids)))
    return ids


print("=== solo")
for n, p in R.items():
    run([p], n)

print()
print("=== [bad, A, B] exact handler executed at idx1")
for a in R:
    for b in R:
        run(["bad_path", R[a], R[b]], "bad,%s,%s" % (a, b))
