# -*- coding: utf-8 -*-
"""Batch ordering / handler-vs-request mapping probe."""
import json, itertools, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092/lp-json/lp/v2"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})

PUB = "/lp-json/lp/v2/ping?echo=x"
ADM = "/lp-json/lp/v2/admin/options"
STA = "/lp-json/lp/v2/admin/stats"
POSTS = "/lp-json/lp/v2/posts"


def batch(reqs, method="POST", outer=None):
    body = {"requests": reqs}
    r = S.request(method, BASE + "/batch", json=body, timeout=25)
    try:
        j = r.json()
    except Exception:
        return r.status_code, {"raw": r.text[:300]}
    return r.status_code, j


def show(label, reqs, **kw):
    st, j = batch(reqs, **kw)
    print("-" * 70)
    print(label, "-> HTTP", st)
    for i, item in enumerate(j.get("responses", []) if isinstance(j, dict) else []):
        b = item.get("body")
        s = json.dumps(b, ensure_ascii=False) if not isinstance(b, str) else b
        print("   [%d] status=%s body=%s" % (i, item.get("status"), s[:180]))
    if not isinstance(j, dict) or "responses" not in j:
        print("   ", json.dumps(j, ensure_ascii=False)[:300])


pairs = [[PUB, ADM], [ADM, PUB], [POSTS, ADM], [ADM, POSTS], [PUB, STA], [STA, PUB]]
for p in pairs:
    show("paths=%s" % json.dumps(p), [{"path": x} for x in p])

show("explicit methods", [
    {"path": PUB, "method": "GET"},
    {"path": ADM, "method": "GET"},
])

show("dup key same route", [
    {"path": "/lp-json/lp/v2/batch", "method": "POST",
     "body": {"requests": [{"path": ADM}]}},
    {"path": PUB},
])

show("nested first", [
    {"path": "/lp-json/lp/v2/batch", "method": "POST",
     "body": {"requests": [{"path": PUB}]}},
    {"path": ADM},
])
