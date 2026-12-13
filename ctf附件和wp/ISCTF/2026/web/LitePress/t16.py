# -*- coding: utf-8 -*-
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

r = S.get(BASE + "/login", timeout=20)
body = r.text
# strip css
body = re.sub(r"<style.*?</style>", "", body, flags=re.S)
body = re.sub(r"<script.*?</script>", "", body, flags=re.S)
print("=== /login status", r.status_code, "len", len(r.text))
print(body[:3000])
print()
print("=== cookies:", S.cookies.get_dict())
