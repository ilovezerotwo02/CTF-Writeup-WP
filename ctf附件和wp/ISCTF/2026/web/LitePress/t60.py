# -*- coding: utf-8 -*-
"""Route fuzz inside the REST namespace using rest_no_route as oracle."""
import time, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close", "Accept": "*/*"}
PREFIXES = ["/lp-json/lp/v2/", "/api/"]

WORDS = """ping tags posts search byids archive batch admin admin/stats admin/options
admin/flag admin/config admin/settings admin/login admin/logout admin/user admin/users
admin/secret admin/token admin/session admin/me admin/whoami admin/debug admin/info
admin/env admin/backup admin/export admin/import admin/upload admin/file admin/files
admin/read admin/eval admin/sql admin/db admin/query admin/cache admin/log admin/logs
admin/task admin/tasks admin/cron admin/health admin/status admin/version admin/seed
admin/init admin/install admin/setup admin/register admin/password admin/reset
admin/theme admin/themes admin/plugin admin/plugins admin/widget admin/widgets
admin/comment admin/comments admin/post admin/posts admin/page admin/pages
admin/menu admin/media admin/asset admin/assets admin/dump admin/leak admin/leakflag
option options config setting settings flag secret token session me whoami debug info
env environment backup export import upload file files read eval sql db query cache
log logs task tasks cron health healthz status version seed init install setup
register password reset login logout user users themes theme plugins plugin
widget widgets comment comments post posts page pages menu media asset assets
dump leak get set update create delete list all stat stats system sys core
router routes route dispatch handler handlers api v1 v2 v3 json jsonp
rpc soap xml graphql rest server internal private public test dev""".split()

seen = set()
targets = []
for w in WORDS:
    for p in PREFIXES:
        u = p + w
        if u not in seen:
            seen.add(u); targets.append(u)

print("fuzzing %d routes" % len(targets))
hits = []
for u in targets:
    for attempt in range(3):
        try:
            r = requests.get(BASE + u, headers=UA, timeout=15)
            break
        except Exception:
            r = None
            time.sleep(0.4 * (attempt + 1))
    if r is None:
        continue
    t = r.text.strip()
    if "rest_no_route" in t:
        continue
    hits.append((u, r.status_code, r.headers.get("Content-Type", ""), t[:160].replace("\n", " ")))

print()
print("=== non-404 API routes: %d" % len(hits))
for u, sc, ct, body in hits:
    print("%-40s %-4s %-28s %s" % (u, sc, ct.split(";")[0], body))

print()
print("=== OPTIONS /lp-json/lp/v2 and /api")
for u in ["/lp-json/lp/v2", "/lp-json/lp/v2/", "/api", "/api/"]:
    try:
        r = requests.request("OPTIONS", BASE + u, headers=UA, timeout=15)
        print("%-20s %s allow=%r ct=%r body=%r" % (u, r.status_code, r.headers.get("Allow"),
                                                   r.headers.get("Content-Type"), r.text[:120]))
    except Exception as e:
        print(u, "conn", e)
