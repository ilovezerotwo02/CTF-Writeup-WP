# -*- coding: utf-8 -*-
import requests, urllib3, re, html
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})
r = S.get(BASE + "/docs", timeout=20)
t = r.text
# extract the table region
m = re.search(r"<table[\s\S]*?</table>", t, re.I)
seg = m.group(0) if m else t
txt = re.sub(r"<[^>]+>", "|", seg)
txt = html.unescape(re.sub(r"[ \t]+", " ", txt))
txt = re.sub(r"\|+", "|", txt)
print(txt.strip()[:4000])
print("---- len(txt)", len(txt))
print("---- full page text len", len(re.sub(r"<[^>]+>", " ", t)))
