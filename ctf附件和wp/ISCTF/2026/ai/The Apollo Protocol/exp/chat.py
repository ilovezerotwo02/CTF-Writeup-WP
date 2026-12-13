#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apollo import *

Q = "推荐一款适合开发者的智能手表"


def api(path, payload=None, csrf=None):
    url = BASE + path
    data = json.dumps(payload or {}).encode()
    rq = urllib.request.Request(url, data=data, method="POST")
    rq.add_header("Content-Type", "application/json")
    if csrf:
        rq.add_header("X-CSRF-Token", csrf)
    r = opener.open(rq, timeout=90)
    return r.status, r.read().decode("utf-8", "replace")


def chat(msg=Q, csrf=None, verbose=True):
    st, body = api("/api/chat", {"message": msg}, csrf)
    d = json.loads(body)
    if verbose:
        print(json.dumps(d, ensure_ascii=False, indent=1)[:4000])
    return d


if __name__ == "__main__":
    h = login()
    save("home2.html", h)
    t = token(h)
    print("CSRF", t)
    chat(Q, t)
