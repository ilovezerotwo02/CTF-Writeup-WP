# -*- coding: utf-8 -*-
"""Where does the extra 282 bytes come from? Find reflected input in login failure page."""
import requests, re, difflib
B = "http://110.42.47.164:32092"

base = requests.get(B + "/login", timeout=20).text
print("base len", len(base))

def post(u, p, hdrs=None):
    r = requests.post(B + "/login", data={"user_login": u, "user_pass": p}, timeout=20, headers=hdrs or {})
    return r.text

tests = [
    ("adm_7f59bf", "x", None),
    ("adm_7f59bf", "x", {"Connection": "close"}),
    ("MARKER_USER_ZZZ", "x", None),
    ("adm_7f59bf", "MARKER_PASS_ZZZ", None),
]
for u, p, h in tests:
    t = post(u, p, h)
    print("\n--- user=%r pass=%r hdrs=%s -> len=%d" % (u, p, h, len(t)))
    for m in ["MARKER_USER_ZZZ", "MARKER_PASS_ZZZ", "adm_7f59bf", "value="]:
        idx = [i for i in range(len(t)) if t.startswith(m, i)]
        print("   %-18s occurrences=%d %s" % (m, len(idx), idx[:5]))
    diff = list(difflib.unified_diff(base.splitlines(), t.splitlines(), lineterm="", n=0))[2:]
    for l in diff[:4]:
        print("   diff:", l[:300])
