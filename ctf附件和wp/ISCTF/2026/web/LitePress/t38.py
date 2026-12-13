# -*- coding: utf-8 -*-
"""Inspect /tools/hash page body (forms, param names, result rendering)."""
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

r = S.get(BASE + "/tools/hash", timeout=20)
t = r.text
t2 = re.sub(r"<style[^>]*>.*?</style>", "[STYLE]", t, flags=re.S)
t2 = re.sub(r"<script[^>]*>.*?</script>", "[SCRIPT]", t2, flags=re.S)
t2 = re.sub(r"\n\s*\n", "\n", t2)
m = re.search(r"<main.*?</main>", t2, flags=re.S)
print(m.group(0) if m else t2[:5000])
print()
print("=== forms/inputs raw")
for mm in re.finditer(r"<form[^>]*>|<input[^>]*>|<select[^>]*>|<option[^>]*>|<button[^>]*>", t):
    print(mm.group(0))
