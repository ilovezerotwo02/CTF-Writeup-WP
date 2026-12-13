# -*- coding: utf-8 -*-
"""Dump what lp_auth=1 changes on /admin, and try the REST admin routes with it."""
import requests, re, difflib

B = "http://110.42.47.164:32092"
def get(url, cookies=None, headers=None):
    for _ in range(3):
        try:
            return requests.get(url, cookies=cookies, headers=headers, timeout=15,
                                allow_redirects=False)
        except Exception:
            pass
    return None

base = get(B + "/admin")
hit = get(B + "/admin", cookies={"lp_auth": "1"})
print("base len=%d hit len=%d" % (len(base.content), len(hit.content)))
bl = base.text.splitlines()
hl = hit.text.splitlines()
for line in difflib.unified_diff(bl, hl, "base", "lp_auth=1", n=3, lineterm=""):
    print(line[:400])

print("\n=== REST with lp_auth=1")
for p in ["/lp-json/lp/v2/admin/options", "/lp-json/lp/v2/admin/stats"]:
    for ck in [{"lp_auth": "1"}, {"lp_auth": "true"}, {"lp_auth": "admin"}, {"lp_auth": "adm_7f59bf"}]:
        r = get(B + p, cookies=ck)
        print("  %-34s %-22s %s %r" % (p, list(ck.values())[0], r.status_code, r.text[:200]))

print("\n=== other lp_auth values on /admin")
for v in ["1", "true", "yes", "on", "admin", "adm_7f59bf", "0", "", "2"]:
    r = get(B + "/admin", cookies={"lp_auth": v})
    print("  lp_auth=%-12r %s len=%d has_login_prompt=%s" % (v, r.status_code, len(r.content), "请先" in r.text))
