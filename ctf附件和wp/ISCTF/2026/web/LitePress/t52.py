# -*- coding: utf-8 -*-
"""/api alias reconnaissance: how paths are matched."""
import time, requests, urllib3
urllib3.disable_warnings()
BASE = "http://110.42.47.164:32092"
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close"}


def g(path, label=None):
    try:
        r = requests.get(BASE + path, headers=UA, timeout=20, allow_redirects=False)
        b = r.text.strip().replace("\n", " ")[:120]
        print("%-56s %s %s" % (label or path, r.status_code, b))
    except Exception as e:
        print("%-56s EXC %s" % (label or path, type(e).__name__))


print("=== does /api alias anything?")
for p in ["/api/zzzz", "/zzzz", "/api", "/api/", "/api/ping", "/api/v2/ping",
          "/lp-json/ping", "/lp-json", "/lp-json/", "/lp-json/lp/v2",
          "/lp-json/lp/v2/", "/lp-json/lp/v3/ping", "/lp-json/lp/ping",
          "/lp/v2/ping", "/v2/ping", "/lp-json/lp/v2/ping/"]:
    g(p)

print()
print("=== suffix/prefix matching on api alias")
for p in ["/api/ping/admin/options", "/api/admin/options/ping",
          "/api/pingx", "/api/xping", "/api/PING", "/api/ping?echo=1",
          "/api/admin/options", "/api/admin/stats", "/api/admin",
          "/api/../lp-json/lp/v2/ping", "/api/x/../ping"]:
    g(p)

print()
print("=== does /api/ping run other handlers when params differ?")
for p in ["/api/ping?echo=a", "/api/ping?per_page=1", "/api/posts?omit=1",
          "/api/byids?ids=1", "/api/byids?ids[]=1&ids[]=2",
          "/api/archive?year=2026", "/api/search?q=LitePress",
          "/api/tags?per_page=1"]:
    g(p)
