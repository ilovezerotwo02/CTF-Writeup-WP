# -*- coding: utf-8 -*-
import json, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})


def g(path, raw=False):
    r = S.get(BASE + path, timeout=25)
    return r


r = g("/?tag=php%27")
print("[%s] len=%s ct=%s" % (r.status_code, len(r.content), r.headers.get("Content-Type")))
print(r.text[:6000])
