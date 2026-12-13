# -*- coding: utf-8 -*-
import requests, urllib3, re, html
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

for p in ("/admin", "/tools/hash", "/stats", "/login", "/docs"):
    r = S.get(BASE + p, timeout=20)
    t = r.text
    body = re.sub(r"<style.*?</style>", "", t, flags=re.S)
    txt = re.sub(r"<script.*?</script>", "", body, flags=re.S)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(re.sub(r"[ \t]+", " ", txt))
    txt = re.sub(r"\n\s*\n+", "\n", txt).strip()
    print("=" * 70)
    print(p, r.status_code, len(t))
    print(txt[:2500])
