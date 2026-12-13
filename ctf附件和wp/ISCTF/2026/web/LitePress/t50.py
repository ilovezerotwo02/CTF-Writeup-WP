# -*- coding: utf-8 -*-
"""Error-leak sweep: arrays/objects into every param of every endpoint, collect PHP warnings."""
import re, json, time, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close"}


def req(method, path, tries=3, **kw):
    last = None
    for i in range(tries):
        try:
            kw.setdefault("timeout", 25)
            h = dict(UA)
            h.update(kw.pop("headers", {}) or {})
            return requests.request(method, BASE + path, headers=h, **kw)
        except Exception as e:
            last = e
            time.sleep(1.0 * (i + 1))
    raise last


def warn_scan(text):
    out = []
    for m in re.finditer(r"(Warning|Notice|Deprecated|Fatal error|Uncaught|Parse error)[^<\n]{0,300}", text):
        out.append(" ".join(m.group(0).split()))
    return out


endpoints = [
    ("GET", "/", ["tag", "p", "page", "id"]),
    ("GET", "/archive", ["year", "tag", "page"]),
    ("GET", "/search", ["q", "page"]),
    ("GET", "/stats", ["year", "tag"]),
    ("GET", "/export", ["type", "format", "file"]),
    ("GET", "/tools/hash", ["algo", "s"]),
    ("GET", "/lp-json/lp/v2/ping", ["echo"]),
    ("GET", "/lp-json/lp/v2/tags", ["per_page"]),
    ("GET", "/lp-json/lp/v2/posts", ["per_page", "omit"]),
    ("GET", "/lp-json/lp/v2/search", ["q"]),
    ("GET", "/lp-json/lp/v2/byids", ["ids"]),
    ("GET", "/lp-json/lp/v2/archive", ["year"]),
]

seen = set()
for method, path, params in endpoints:
    for p in params:
        for payload in ["a[]=1", "a[a]=1", "a[x][y]=1"]:
            qs = "?" + payload.replace("a", p, 1)
            try:
                r = req(method, path + qs)
            except Exception as e:
                print("%-42s EXC %s" % (path + qs, e))
                continue
            ws = warn_scan(r.text)
            if ws:
                for w in ws:
                    if w not in seen:
                        seen.add(w)
                        print("%-44s -> %s" % (path + qs, w[:280]))

print()
print("=== POST endpoints with arrays")
posts = [("/login", "user_login"), ("/login", "user_pass"),
         ("/contact", "contact_name"), ("/contact", "contact_msg")]
for path, p in posts:
    for payload in [{p + "[]": "1"}, {p: {"a": "1"}}]:
        try:
            r = req("POST", path, data=payload)
        except Exception as e:
            print(path, payload, "EXC", e)
            continue
        for w in warn_scan(r.text):
            if w not in seen:
                seen.add(w)
                print("%-44s -> %s" % (path + " " + str(payload), w[:280]))
print("done")
