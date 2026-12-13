#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Apollo Protocol - ISCTF 2026 ai_security - recon helper"""
import urllib.request, urllib.parse, http.cookiejar, re, sys, time, json, os
import http.client
http.client._MAXLINE = 200000

BASE = "http://110.42.47.164:32003"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
os.makedirs(OUT, exist_ok=True)

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"),
                     ("Accept", "text/html,application/xhtml+xml,*/*"),
                     ("Accept-Language", "zh-CN,zh;q=0.9"),
                     ("Connection", "close")]


def req(path, data=None, retries=6):
    url = path if path.startswith("http") else BASE + path
    body = urllib.parse.urlencode(data, doseq=True).encode() if data else None
    last = None
    for i in range(retries):
        try:
            r = opener.open(urllib.request.Request(url, data=body), timeout=40)
            return r.status, r.read().decode("utf-8", "replace"), r.geturl()
        except Exception as e:
            last = e
            time.sleep(1.0 + i)
    raise last


def token(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    if not m:
        m = re.search(r'csrf-token" content="([^"]+)"', html)
    return m.group(1) if m else None


def strip(html):
    html = re.sub(r"<script[\s\S]*?</script>", "", html)
    html = re.sub(r"<style[\s\S]*?</style>", "", html)
    html = re.sub(r"<[^>]+>", "\n", html)
    lines = [l.strip() for l in html.split("\n")]
    return "\n".join([l for l in lines if l])


def save(name, html):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(html)
    with open(p + ".txt", "w", encoding="utf-8") as f:
        f.write(strip(html))
    return p


def login(key="sk-test1234567890"):
    st, h, _ = req("/login")
    t = token(h)
    st, h, u = req("/login", {"csrf_token": t, "api_key": key})
    print("[login]", st, u)
    return h


if __name__ == "__main__":
    h = login()
    save("home.html", h)
    print(strip(h)[:800])
