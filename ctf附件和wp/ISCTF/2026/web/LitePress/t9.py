# -*- coding: utf-8 -*-
import json, sqlite3, requests, urllib3, re
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

print("=== local sqlite parser: which SQL gives 'near php: syntax error'")
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE posts(id INTEGER, title TEXT, tags TEXT)")
cands = [
    "SELECT id, title FROM posts WHERE tags = php",
    "SELECT id, title FROM posts WHERE tags LIKE %php%",
    "SELECT id, title FROM posts WHERE tags LIKE '%php%'",
    "SELECT id, title FROM posts WHERE tags IN (php)",
    "SELECT id, title FROM posts WHERE tags MATCH php",
    "SELECT id, title FROM posts WHERE php",
    "SELECT id, title FROM posts ORDER BY php DESC",
    "SELECT id, title FROM posts WHERE tags LIKE '%php%' AND 1 php",
]
for q in cands:
    try:
        db.execute(q).fetchall()
        print("OK   ", q)
    except Exception as e:
        print("ERR  ", q, "->", e)

print()
print("=== tag page sanity")
for t in ["php", "cms", "security", "rest", "sqlite", "api"]:
    r = S.get(BASE + "/?tag=" + t, timeout=20)
    body = r.text
    print("%-10s [%s] len=%s err=%s" % (t, r.status_code, len(body), "Fatal error" in body))
