# -*- coding: utf-8 -*-
"""t92: 读全所有小端点原文 + 4 个 PNG 的魔数与内容扫描"""
import re, hashlib, os
import requests

BASE = "http://110.42.47.164:32092"
UA = {"User-Agent": "Mozilla/5.0", "Connection": "close"}
S = requests.Session()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

PAT = re.compile(rb"flag\{[^}]{0,80}\}|isctf\{[^}]{0,80}\}|ISCTF\{[^}]{0,80}\}|ctf\{[^}]{0,80}\}", re.I)

def get(path, **kw):
    for i in range(3):
        try:
            return S.get(BASE + path, headers=UA, timeout=30, **kw)
        except Exception as e:
            if i == 2: print("  FAIL", path, e); return None

print("=== 小端点原文 ===")
for p in ["/robots.txt", "/sitemap.xml", "/feed", "/rss", "/healthz", "/health", "/docs"]:
    r = get(p)
    if r is None: continue
    print("\n--- %s  st=%d len=%d md5=%s" % (p, r.status_code, len(r.content), hashlib.md5(r.content).hexdigest()[:8]))
    if p != "/docs":
        print(r.text[:2500])
    else:
        for m in PAT.finditer(r.content):
            print("  !! FLAG PATTERN:", m.group(0))

print("\n=== 4 个 PNG ===")
pngs = ["/assets/globe.png", "/assets/logo.png", "/assets/mascot.png", "/assets/sponsor.png"]
for p in pngs:
    r = get(p)
    if r is None: continue
    b = r.content
    fn = os.path.join(OUT, os.path.basename(p))
    open(fn, "wb").write(b)
    print("\n--- %s st=%d len=%d md5=%s" % (p, r.status_code, len(b), hashlib.md5(b).hexdigest()[:8]))
    print("  head64:", b[:64].hex())
    print("  ascii :", b[:16])
    # PNG 结构
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        off, chunks = 8, []
        while off + 8 <= len(b) and len(chunks) < 40:
            ln = int.from_bytes(b[off:off+4], "big")
            ct = b[off+4:off+8]
            chunks.append((ct.decode("latin1"), ln, off))
            if ct == b"IEND":
                print("  IEND at %d, trailing %d bytes" % (off, len(b) - (off + 12)))
                print("  trailing:", b[off+12:off+12+200])
                break
            off += 12 + ln
        print("  chunks:", [(c[0], c[1]) for c in chunks])
        # tEXt / zTXt / iTXt 内容
        for ct, ln, o in chunks:
            if ct in ("tEXt", "zTXt", "iTXt"):
                print("  !! %s payload:" % ct, b[o+8:o+8+min(ln, 300)])
    else:
        print("  NOT a PNG!")
        print("  first 400 bytes:", b[:400])
    for m in PAT.finditer(b):
        print("  !! FLAG PATTERN:", m.group(0))

print("\n=== /assets/ 目录探测 ===")
names = ["", "index.php", "index.html", ".htaccess", "flag.txt", "flag", "config.php",
         "logo.png", "globe.png", "mascot.png", "sponsor.png", "logo.png.bak"]
for n in names:
    r = get("/assets/" + n)
    if r is None: continue
    print("  /assets/%-14s st=%d len=%d ct=%s" % (n or "(dir)", r.status_code, len(r.content),
                                                  r.headers.get("Content-Type", "")[:30]))
