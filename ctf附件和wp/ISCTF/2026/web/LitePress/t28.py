# -*- coding: utf-8 -*-
import requests, urllib3, re, html
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

r = S.get(BASE + "/docs", timeout=20)
t = r.text
body = re.sub(r"<style.*?</style>", "", t, flags=re.S)
txt = re.sub(r"<script.*?</script>", "", body, flags=re.S)
txt = re.sub(r"<[^>]+>", " ", txt)
txt = html.unescape(re.sub(r"[ \t]+", " ", txt))
txt = re.sub(r"\n\s*\n+", "\n", txt).strip()
print(txt[2000:6000])
print("=" * 60)
print("raw forms/inputs:")
for m in re.finditer(r"<(form|input|select|textarea|button)[^>]*>", t, re.I):
    print(m.group(0)[:200])
