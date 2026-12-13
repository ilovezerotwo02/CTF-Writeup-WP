import sys, os, zipfile, json, io, struct, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
JAR = os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar")
z = zipfile.ZipFile(JAR)
names = z.namelist()
print("jar entries:", len(names))

out = open(os.path.join(BASE, "jaraudit.txt"), "w", encoding="utf-8")

# ---------- 1) lang 文件里找自定义 ----------
print("\n[1] lang files")
langs = [n for n in names if n.startswith("assets/minecraft/lang/")]
print("  count:", len(langs))
for n in langs:
    b = z.read(n)
    if len(b) > 400000:
        continue
    t = b.decode("utf-8", "replace")
    for kw in ("ISCTF", "isctf", "flag", "f00001111", "ConGratu", "Your_Own", "C0mplet", "on5"):
        if kw in t:
            print("   HIT", n, kw)

# ---------- 2) credits.json ----------
print("\n[2] credits.json")
cb = z.read("assets/minecraft/texts/credits.json")
print("  size", len(cb), "sha1", hashlib.sha1(cb).hexdigest())
t = cb.decode("utf-8", "replace")
for kw in ("ISCTF", "isctf", "flag", "f00001111", "\u00a7"):
    print("   %-12s count=%d" % (kw, t.count(kw)))
# 结构
try:
    cj = json.loads(t)
    print("  json ok, len", len(cj))
except Exception as e:
    print("  json fail", e)

# ---------- 3) 全部 png：IEND 后是否有尾随数据 ----------
print("\n[3] png trailing data after IEND")
sus = []
for n in names:
    if not n.lower().endswith(".png"):
        continue
    b = z.read(n)
    i = b.rfind(b"IEND")
    if i < 0:
        print("   NO IEND", n, len(b))
        continue
    end = i + 8
    if len(b) > end + 4:
        sus.append((n, len(b), len(b) - end))
        print("   TRAILING", n, "size", len(b), "trailing", len(b) - end)
print("  suspicious png:", len(sus))

# ---------- 4) 全部 png：不属于原版的（按大小异常/名字） ----------
print("\n[4] png size outliers (top 25 biggest)")
pngs = [(n, len(z.read(n))) for n in names if n.lower().endswith(".png")]
pngs.sort(key=lambda x: -x[1])
for n, s in pngs[:25]:
    print("   %8d  %s" % (s, n))
print("  total png:", len(pngs))

# ---------- 5) 非 png/class 的可疑文本资源 ----------
print("\n[5] text-ish assets containing non-ascii CJK")
for n in names:
    if n.endswith("/"):
        continue
    if n.endswith((".class", ".png", ".ogg", ".dat", ".nbt", ".json")) and "texts" not in n:
        continue
    b = z.read(n)
    if len(b) > 2_000_000:
        continue
    try:
        t = b.decode("utf-8")
    except Exception:
        continue
    cjk = sum(1 for ch in t if "\u4e00" <= ch <= "\u9fff")
    if cjk > 0:
        print("   %-70s cjk=%d size=%d" % (n, cjk, len(b)))

out.close()
