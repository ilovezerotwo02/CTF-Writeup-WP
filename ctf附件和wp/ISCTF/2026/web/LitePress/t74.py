# -*- coding: utf-8 -*-
"""v1 /api dispatcher: different route table? different batch impl? different auth?"""
import requests, re, json
B = "http://110.42.47.164:32092"
S = requests.Session(); S.headers.update({"Connection": "close"})

def req(method, path, **kw):
    for _ in range(3):
        try:
            return S.request(method, B + path, timeout=20, **kw)
        except Exception:
            pass
    return None

def sh(t, n=260):
    return re.sub(r"\s+", " ", t)[:n]

print("=== 1. /api bare vs with query")
for p in ["/api/ping", "/api/ping?", "/api/ping?x", "/api/ping?x=1", "/api/ping/x", "/api/Ping", "/api/PING"]:
    r = req("GET", p)
    ct = r.headers.get("Content-Type", "")
    print("  %-16s %s %-26s %s" % (p, r.status_code, ct, sh(r.text, 120)))

print("\n=== 2. /api/* fuzz (bare, no query)")
NAMES = """ping tags posts post search byids archive batch admin admin/stats admin/options
admin/flag admin/config admin/settings admin/login admin/user admin/users admin/secret
admin/debug admin/backup admin/export admin/read admin/sql admin/db admin/env admin/cache
admin/index admin/home admin/dashboard admin/session admin/token admin/key admin/api
option options config settings flag secret token key debug dump leak info status stats
health healthz version whoami me session login logout user users auth credential
sql query exec eval system shell cmd run read file files download upload export import
data db database sqlite backup restore log logs env phpinfo test demo api v1 v2 v3""".split()
hits = []
for n in NAMES:
    r = req("GET", "/api/" + n)
    if r is None:
        continue
    ct = r.headers.get("Content-Type", "")
    isjson = "json" in ct
    if isjson or r.status_code not in (404,):
        hits.append((n, r.status_code, ct, len(r.content)))
        print("  HIT %-22s %s %-28s len=%d %s" % (n, r.status_code, ct, len(r.content), sh(r.text, 110)))
print("  total hits:", len(hits))

print("\n=== 3. /api/batch with various path shapes")
for pl in [
    {"requests": [{"path": "/lp-json/lp/v2/admin/options"}]},
    {"requests": [{"path": "/api/admin/options"}]},
    {"requests": [{"path": "admin/options"}]},
    {"requests": [{"path": "/admin/options"}]},
    {"requests": [{"path": "/lp-json/lp/v2/admin/stats"}]},
    {"requests": [{"path": "/api/admin/stats"}]},
    {"requests": [{"path": "/api/ping"}]},
]:
    r = req("POST", "/api/batch", json=pl)
    print("  %-52s %s %s" % (json.dumps(pl), r.status_code, sh(r.text, 200)))

print("\n=== 4. /api/ping as batch carrier? /api/batch GET?")
for m, p in [("GET", "/api/batch"), ("POST", "/api/batch"), ("PUT", "/api/batch")]:
    r = req(m, p, json={"requests": []})
    print("  %-5s %-12s %s %s" % (m, p, r.status_code, sh(r.text, 140)))
