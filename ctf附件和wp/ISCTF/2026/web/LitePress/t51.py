# -*- coding: utf-8 -*-
"""Route fuzz: hidden endpoints at site root and under the REST API."""
import time, requests, urllib3
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
PFX = "/lp-json/lp/v2"
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close"}

root = """admin debug info phpinfo config flag source src test dev api upload files static assets
logs tmp data db sqlite backup old v1 api/v1 admin/config admin/flag admin/info admin/debug
admin/users admin/posts admin/comments admin/export admin/import admin/login admin/session
admin/logout admin/settings admin/options admin/stats admin/publish admin/delete admin/update
admin/create admin/whoami admin/me admin/backup admin/log admin/logs admin/upload admin/tools
admin/preview admin/render admin/theme admin/db admin/sql admin/query admin/dump admin/flag.php
config.php.bak index.php.bak src/index.php app/index.php app/config.php app/src/config.php
tmp/appdata/app.db appdata/app.db data/app.db includes/config.php config/config.php
.env.example .git/config composer.lock package.json Dockerfile docker-compose.yml
phpinfo.php info.php test.php debug.php flag.php shell.php""".split()

api = """ping tags posts search byids archive batch admin/stats admin/options admin admin/config
admin/flag admin/info admin/debug admin/users admin/session admin/login admin/me admin/whoami
admin/export admin/import admin/publish admin/delete admin/update admin/create admin/dump
admin/sql admin/query admin/theme admin/options/all options config settings status health
version info debug routes list""".split()


def probe(path, label):
    try:
        r = requests.get(BASE + path, headers=UA, timeout=20, allow_redirects=False)
        if r.status_code not in (404,):
            body = r.text.strip().replace("\n", " ")[:110]
            return "%s %-46s %s" % (r.status_code, label, body)
        return None
    except Exception as e:
        return "ERR %-46s %s" % (label, type(e).__name__)


tasks = [("/" + p, p) for p in root] + [(PFX + "/" + p, "api/" + p) for p in api]
with ThreadPoolExecutor(max_workers=16) as ex:
    for res in ex.map(lambda t: probe(*t), tasks):
        if res:
            print(res)
print("done", len(tasks))
