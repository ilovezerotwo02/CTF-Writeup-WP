# -*- coding: utf-8 -*-
"""t96: 完整 dump /docs、/about、/stats、/admin 的纯文本 + 所有 HTML 结构"""
import re
import requests

BASE = "http://110.42.47.164:32092"
S = requests.Session()
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close"}

def plain(t):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()

for p, ck in [("/docs", None), ("/about", None), ("/stats", None), ("/admin", "lp_auth=1")]:
    h = dict(UA)
    if ck: h["Cookie"] = ck
    r = S.get(BASE + p, headers=h, timeout=25)
    print("=" * 72)
    print("%s  st=%d len=%d" % (p, r.status_code, len(r.content)))
    print("-" * 72)
    print(plain(r.text))
