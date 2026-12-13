# -*- coding: utf-8 -*-
"""t84: 拉 JS/CSS 资产 + grep 凭据关键字；lp_auth=1 下的全站页面差分"""
import re, os, sys, hashlib, time
import requests

BASE = "http://110.42.47.164:32092"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0", "Connection": "close"})

def get(path, cookie=None, **kw):
    for i in range(3):
        try:
            h = {}
            if cookie:
                h["Cookie"] = cookie
            r = S.get(BASE + path, headers=h, timeout=15, allow_redirects=False, **kw)
            return r
        except Exception as e:
            if i == 2:
                return None
            time.sleep(0.6)

os.makedirs("assets", exist_ok=True)

# ---------- 1. 收集资产引用 ----------
pages = ["/", "/login", "/admin", "/docs", "/about", "/contact", "/stats",
         "/archive", "/search?q=a", "/tools/hash?algo=md5&s=abc", "/feed", "/?p=1"]
assets = set()
for p in pages:
    r = get(p, cookie="lp_auth=1")
    if not r:
        print("FAIL", p); continue
    for m in re.finditer(r'''(?:src|href)=["']([^"']+)["']''', r.text):
        u = m.group(1)
        if re.search(r'\.(js|css|json|map|txt|xml)(\?|$)', u) or u.startswith("/assets/") or u.startswith("/static/"):
            if not u.startswith("http"):
                assets.add(u)
print("=== 资产引用 ===")
for a in sorted(assets):
    print(" ", a)

# ---------- 2. 下载并 grep ----------
KW = ["lp_auth", "lp_admin", "token", "secret", "batch", "admin/options", "admin/stats",
      "credential", "password", "login", "X-LP", "Authorization", "cookie"]
print("\n=== 资产内容 ===")
for a in sorted(assets):
    r = get(a)
    if not r:
        print("FAIL", a); continue
    body = r.text
    fn = "assets/" + re.sub(r'[^A-Za-z0-9._-]', '_', a.strip("/"))
    open(fn, "w", encoding="utf-8", errors="replace").write(body)
    print("\n-- %s  len=%d md5=%s -> %s" % (a, len(body), hashlib.md5(body.encode()).hexdigest(), fn))
    hits = 0
    for ln in body.splitlines():
        low = ln.lower()
        if any(k.lower() in low for k in KW):
            print("   |", ln.strip()[:300])
            hits += 1
            if hits > 40:
                print("   | ...")
                break
    if hits == 0:
        print("   (no keyword hit)")

# ---------- 3. lp_auth=1 全站差分 ----------
print("\n=== lp_auth=1 页面差分 ===")
targets = ["/", "/export?type=json", "/export?type=csv", "/stats", "/docs", "/about",
           "/contact", "/archive", "/search?q=a", "/tools/hash?algo=md5&s=abc",
           "/feed", "/sitemap.xml", "/healthz", "/admin", "/?p=1", "/?tag=php"]
for t in targets:
    a = get(t)
    b = get(t, cookie="lp_auth=1")
    if not a or not b:
        print("FAIL", t); continue
    ha = hashlib.md5(a.content).hexdigest()
    hb = hashlib.md5(b.content).hexdigest()
    flag = "SAME" if ha == hb else "*** DIFF ***"
    print("%-40s no-cookie len=%-7d %s | lp_auth len=%-7d %s  %s"
          % (t, len(a.content), ha[:8], len(b.content), hb[:8], flag))
    if ha != hb:
        # 打印差异行
        la = a.text.splitlines()
        lb = b.text.splitlines()
        import difflib
        d = list(difflib.unified_diff(la, lb, "nocookie", "lpauth", lineterm="", n=1))
        for line in d[:60]:
            print("    ", line[:400])
