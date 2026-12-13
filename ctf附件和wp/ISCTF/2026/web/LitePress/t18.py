# -*- coding: utf-8 -*-
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})
r = S.get(BASE + "/docs", timeout=20)
b = r.text
b = re.sub(r"<style.*?</style>", "", b, flags=re.S)
b = re.sub(r"<script.*?</script>", "", b, flags=re.S)
b = re.sub(r"<[^>]+>", "\n", b)
b = re.sub(r"\n{2,}", "\n", b)
print(b)
