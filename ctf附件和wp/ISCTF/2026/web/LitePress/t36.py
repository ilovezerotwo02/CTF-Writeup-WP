# -*- coding: utf-8 -*-
"""Extract only the meaningful parts of /login and /admin HTML."""
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

for path in ("/login", "/admin"):
    r = S.get(BASE + path, timeout=20)
    t = r.text
    print("=" * 30, path, r.status_code, "len", len(t), "cookies", S.cookies.get_dict())
    # strip style blocks
    t2 = re.sub(r"<style[^>]*>.*?</style>", "[STYLE]", t, flags=re.S)
    t2 = re.sub(r"\n\s*\n", "\n", t2)
    print(t2[:6000])
    print()
