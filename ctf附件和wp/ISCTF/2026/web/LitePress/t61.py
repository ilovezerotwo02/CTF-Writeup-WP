# -*- coding: utf-8 -*-
"""Route fuzz v2: correct oracle — live = JSON content-type OR non-404 OR non-HTML-404."""
import time, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close", "Accept": "*/*"}
PREFIXES = ["/lp-json/lp/v2/"]

WORDS = """ping tags posts search byids archive batch admin admin/stats admin/options
admin/flag admin/config admin/settings admin/login admin/logout admin/user admin/users
admin/secret admin/token admin/session admin/me admin/whoami admin/debug admin/info
admin/env admin/backup admin/export admin/import admin/upload admin/file admin/files
admin/read admin/eval admin/sql admin/db admin/query admin/cache admin/log admin/logs
admin/task admin/tasks admin/cron admin/health admin/status admin/version admin/seed
admin/init admin/install admin/setup admin/register admin/password admin/reset
admin/theme admin/themes admin/plugin admin/plugins admin/widget admin/widgets
admin/comment admin/comments admin/post admin/posts admin/page admin/pages
admin/menu admin/media admin/asset admin/assets admin/dump admin/leak
option options config setting settings flag secret token session me whoami debug info
env environment backup export import upload file files read eval sql db query cache
log logs task tasks cron health healthz status version seed init install setup
register password reset login logout user users themes theme plugins plugin
widget widgets comment comments post posts page pages menu media asset assets
dump leak get set update create delete list all stat stats system sys core
router routes route dispatch handler handlers v1 v2 v3 json jsonp
rpc soap xml graphql rest server internal private public test dev""".split()

live = []
seen = set()
for w in WORDS:
    for p in PREFIXES:
        u = p + w
        if u in seen:
            continue
        seen.add(u)
        r = None
        for attempt in range(3):
            try:
                r = requests.get(BASE + u, headers=UA, timeout=15)
                break
            except Exception:
                time.sleep(0.4 * (attempt + 1))
        if r is None:
            continue
        ct = r.headers.get("Content-Type", "")
        isjson = "json" in ct
        is_html_404 = r.status_code == 404 and "html" in ct
        if isjson or (not is_html_404 and r.status_code != 404):
            live.append((u, r.status_code, ct.split(";")[0], r.text[:200].replace("\n", " ")))

print("=== LIVE routes (%d / %d probed)" % (len(live), len(seen)))
for u, sc, ct, body in live:
    print("%-42s %-4s %-20s %s" % (u.replace("/lp-json/lp/v2/", "~"), sc, ct, body))
