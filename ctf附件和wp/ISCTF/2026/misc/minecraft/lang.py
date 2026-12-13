import sys, os, zipfile, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
z = zipfile.ZipFile(os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar"))
raw = z.read("assets/minecraft/lang/en_us.json")
print("size", len(raw))
t = raw.decode("utf-8")
d = json.loads(t)
print("keys:", len(d))
print("sha1-ish len:", len(t))

# 1) 可疑关键词
print("\n[1] keyword scan")
for kw in ("ISCTF", "isctf", "flag", "Flag", "FLAG", "f00001111", "ConGratu", "Your_Own", "C0mplet", "on5",
           "\u00a7", "Part", "morse", "Morse", "base32", "Base32"):
    hits = [(k, v) for k, v in d.items() if isinstance(v, str) and kw in v]
    if hits:
        print("  %-12s %d" % (kw, len(hits)))
        for k, v in hits[:20]:
            print("     %-60s = %r" % (k, v))

# 2) 非 ASCII 值
print("\n[2] values with non-ASCII")
n = 0
for k, v in d.items():
    if isinstance(v, str) and any(ord(c) > 127 for c in v):
        n += 1
        print("  %-60s = %r" % (k, v))
print("  total non-ascii:", n)

# 3) 异常长的值
print("\n[3] longest values")
items = [(k, v) for k, v in d.items() if isinstance(v, str)]
items.sort(key=lambda kv: -len(kv[1]))
for k, v in items[:12]:
    print("  %-60s len=%4d %r" % (k, len(v), v[:120]))

# 4) 键里带数字/奇怪模式的
print("\n[4] keys matching suspicious patterns")
for k in d:
    if re.search(r"(test|debug|secret|hidden|ctf|puzzle)", k, re.I):
        print("  ", k, "=", repr(d[k])[:100])
