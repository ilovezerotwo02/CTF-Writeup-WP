# -*- coding: utf-8 -*-
"""Recon round 3: login page internals, session cookie, auth routes discovery."""
import json, re, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
API = "/lp-json/lp/v2"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

print("=== GET /login")
r = S.get(BASE + "/login", timeout=20)
print("status", r.status_code, "cookies", S.cookies.get_dict())
print(r.text)

print()
print("=== GET /admin")
r2 = S.get(BASE + "/admin", timeout=20)
print("status", r2.status_code, "cookies", S.cookies.get_dict())
print(r2.text[:3000])
