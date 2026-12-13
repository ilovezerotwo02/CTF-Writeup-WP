# -*- coding: utf-8 -*-
"""Auth surface sweep with retry/backoff."""
import re, time, base64, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
ADM = "/lp-json/lp/v2/admin/options"
STA = "/lp-json/lp/v2/admin/stats"
USER = "adm_7f59bf"
HASH = "$2y$10$7fPgbkMZgT04ncGAPfYxUuH1Arg1o4Vk.QQJTXiFpnI5Izc8kunMG"


def req(method, path, tries=4, **kw):
    last = None
    for i in range(tries):
        try:
            kw.setdefault("timeout", 25)
            kw.setdefault("headers", {})
            kw["headers"].setdefault("User-Agent", "Mozilla/5.0")
            kw["headers"].setdefault("Connection", "close")
            return requests.request(method, BASE + path, **kw)
        except Exception as e:
            last = e
            time.sleep(1.5 * (i + 1))
    raise last


print("=== baseline")
for p, lab in [(ADM, "options"), (STA, "stats")]:
    try:
        r = req("GET", p)
        print("%-12s %s %s" % (lab, r.status_code, r.text[:120].replace("\n", " ")))
    except Exception as e:
        print("%-12s FAIL %s" % (lab, e))

print()
print("=== login error text")
try:
    r = req("POST", "/login", data={"user_login": USER, "user_pass": "zzz"})
    t = " ".join(re.sub(r"<[^>]+>", " ", r.text).split())
    i = t.find("登录")
    print(t[max(0, i - 150): i + 150])
except Exception as e:
    print("FAIL", e)

print()
print("=== cookie sweep")
names = ["lp_admin", "lp_auth", "lp_session", "lp_token", "lp_logged_in",
         "is_admin", "admin", "auth", "session", "lp_user", "lp_role"]
vals = [USER, "1", "true", "admin"]
hits = 0
for n in names:
    for v in vals:
        try:
            r = req("GET", ADM, cookies={n: v})
            if r.status_code != 403:
                print("HIT", n, "=", v, "->", r.status_code, r.text[:200])
                hits += 1
        except Exception as e:
            print("err", n, v, e)
print("cookie hits:", hits)

print()
print("=== basic auth")
for pw in ["", "admin", USER]:
    tok = base64.b64encode(("%s:%s" % (USER, pw)).encode()).decode()
    try:
        r = req("GET", ADM, headers={"Authorization": "Basic " + tok})
        print("basic %-12s %s %s" % (pw[:12], r.status_code, r.text[:90]))
    except Exception as e:
        print("basic err", e)

print()
print("=== login then reuse")
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0"})
try:
    r = s.post(BASE + "/login", data={"user_login": USER, "user_pass": "admin"}, timeout=25)
    print("cookies:", s.cookies.get_dict(), "len", len(r.text))
    r2 = s.get(BASE + ADM, timeout=25)
    print("options:", r2.status_code, r2.text[:120])
except Exception as e:
    print("FAIL", e)
