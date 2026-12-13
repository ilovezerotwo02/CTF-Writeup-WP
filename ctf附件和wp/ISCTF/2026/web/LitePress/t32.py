# -*- coding: utf-8 -*-
"""Discriminating test: is handler index = request index, or = valid-request index?"""
import json, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
API = "/lp-json/lp/v2"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})

P = API + "/ping?echo=P"
S6 = API + "/archive?year=2026"   # 6 rows
T0 = API + "/search?q=zzz"        # 0 rows
X = "nope"


def run(seq, label):
    body = {"requests": [{"path": p} for p in seq]}
    r = S.post(BASE + API + "/batch", json=body, timeout=25)
    j = r.json()
    out = []
    for it in j.get("responses", []):
        b, st = it.get("body"), it.get("status")
        if isinstance(b, dict):
            s = "%s:%s" % (st, b.get("message"))
        elif isinstance(b, list):
            s = "%s:list%d" % (st, len(b))
        else:
            s = "%s:%s" % (st, str(b)[:14])
        out.append(s)
    print("%-30s %s" % (label, "  ".join(out)))


for seq, lab in [
    ([X, P, S6], "X,P,S"),
    ([X, S6, P], "X,S,P"),
    ([X, P, P], "X,P,P"),
    ([X, T0, S6], "X,T,S"),
    ([P, X, S6], "P,X,S"),
    ([X, X, P, S6], "X,X,P,S"),
    ([X, P, S6, T0], "X,P,S,T"),
    ([P, S6, X, T0], "P,S,X,T"),
]:
    run(seq, lab)
