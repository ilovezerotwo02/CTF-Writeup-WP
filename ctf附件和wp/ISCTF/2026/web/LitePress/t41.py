# -*- coding: utf-8 -*-
"""Full text of /docs, /about, /contact, /stats (strip css/js)."""
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})


def clean(t):
    t = re.sub(r"<style[^>]*>.*?</style>", "", t, flags=re.S)
    t = re.sub(r"<script[^>]*>.*?</script>", "", t, flags=re.S)
    m = re.search(r"<main.*?</main>", t, flags=re.S)
    t = m.group(0) if m else t
    t = re.sub(r"</(tr|p|div|h\d|li)>", "\n", t)
    t = re.sub(r"</t[dh]>", " | ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


for p in ("/docs", "/about", "/contact", "/stats"):
    r = S.get(BASE + p, timeout=20)
    print("=" * 25, p, r.status_code)
    print(clean(r.text))
    print()
