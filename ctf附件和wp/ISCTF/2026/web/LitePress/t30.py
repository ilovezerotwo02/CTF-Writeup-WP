# -*- coding: utf-8 -*-
import requests, urllib3, re, html
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})
r = S.get(BASE + "/docs", timeout=20)
t = r.text
m = re.search(r"<table[\s\S]*?</table>", t, re.I)
seg = m.group(0)
rows = re.findall(r"<tr[\s\S]*?</tr>", seg, re.I)
for i, row in enumerate(rows):
    cells = re.findall(r"<t[dh][^>]*>([\s\S]*?)</t[dh]>", row, re.I)
    cells = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c))).strip() for c in cells]
    print(i, cells)
print("=" * 40)
# what follows the table
tail = t[m.end():]
tail = re.sub(r"<style[\s\S]*?</style>", "", tail)
tail = re.sub(r"<script[\s\S]*?</script>", "", tail)
txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tail)))
print(txt[:3000])
