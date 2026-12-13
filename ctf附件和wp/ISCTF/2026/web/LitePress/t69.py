# -*- coding: utf-8 -*-
"""Why does a long password give 22300 bytes? diff failure bodies."""
import requests, difflib, re
B = "http://110.42.47.164:32092"

def post(u, p):
    S = requests.Session(); S.headers.update({"Connection": "close"})
    r = S.post(B + "/login", data={"user_login": u, "user_pass": p}, timeout=20)
    return r.text

base = requests.get(B + "/login", timeout=20).text
print("GET /login len", len(base))

cases = [
    ("adm_7f59bf", "x"),
    ("adm_7f59bf", "x" * 10),
    ("adm_7f59bf", "x" * 30),
    ("adm_7f59bf", "x" * 60),
    ("adm_7f59bf", "x" * 61),
    ("adm_7f59bf", "x" * 72),
    ("adm_7f59bf", "x" * 100),
    ("adm_7f59bf", "x" * 200),
    ("a", "x"),
    ("a" * 30, "x"),
    ("a" * 60, "x"),
]
prev = None
for u, p in cases:
    t = post(u, p)
    diff = [l for l in difflib.unified_diff(base.splitlines(), t.splitlines(), lineterm="", n=0)][2:]
    ins = [l for l in diff if l.startswith("+") and not l.startswith("+++")]
    print("\nuser=%d pass=%d -> len=%d  (%d inserted lines)" % (len(u), len(p), len(t), len(ins)))
    for l in ins[:6]:
        print("   ", l[:200])
