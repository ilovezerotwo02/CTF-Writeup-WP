# -*- coding: utf-8 -*-
import requests, urllib3, re, json
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
USER = "adm_7f59bf"
HASH = "$2y$10$7fPgbkMZgT04ncGAPfYxUuH1Arg1o4Vk.QQJTXiFpnI5Izc8kunMG"

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})

r = S.post(BASE + "/login", data={"user_login": USER, "user_pass": "wrongpass"}, timeout=20, allow_redirects=False)
print("bad login  ->", r.status_code, r.headers.get("Location"), " ".join(r.text.split())[:200])
print("cookies:", S.cookies.get_dict())
