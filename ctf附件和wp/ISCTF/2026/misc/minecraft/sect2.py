import sys, os, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
OV = os.path.join(SAVE, "dimensions", "minecraft", "overworld")

# ---------- 1) 玩家数据（含 § 原样） ----------
print("=" * 78)
print("[1] playerdata")
for p in sorted(glob.glob(os.path.join(SAVE, "players", "data", "*.dat"))):
    print("\n--", os.path.basename(p), os.path.getsize(p), "B")
    d = nbt.load(p)
    for k in d:
        v = d[k]
        if isinstance(v, (int, float, str, bytes)):
            print("   %-28s = %r" % (k, v))
        elif isinstance(v, dict):
            print("   %-28s = dict(%s)" % (k, list(v.keys())))
        elif isinstance(v, list):
            print("   %-28s = list(len=%d)" % (k, len(v)))
    inv = d.get("Inventory", [])
    print("   >>> Inventory slots:", len(inv))
    for it in inv:
        print("   slot", it.get("Slot"), it.get("id"), "count", it.get("count"))
        comp = it.get("components") or {}
        if comp:
            print("      components:", list(comp.keys()))
            bk = comp.get("minecraft:written_book_content")
            if bk:
                print("      title:", bk.get("title"), "| author:", bk.get("author"))
                for i, pg in enumerate(bk.get("pages", [])):
                    print("      PAGE %d: %r" % (i, pg))

# ---------- 2) 原始字节扫描 ----------
print("\n" + "=" * 78)
print("[2] raw byte scan (region + entities + poi)")
pats = [b"\xc2\xa7", b"ISCTF", b"flag", b"Part", b"Your_Own", b"on5_On", b"C0mpleting"]
for sub in ("region", "entities", "poi"):
    root = os.path.join(OV, sub)
    for f in sorted(glob.glob(os.path.join(root, "*.mca"))):
        data = open(f, "rb").read()
        hits = {}
        for pat in pats:
            n = data.count(pat)
            if n:
                hits[pat.decode("utf-8", "replace")] = n
        print("  %-24s %9d B  %s" % (sub + "/" + os.path.basename(f), len(data), hits if hits else "-"))

# ---------- 3) 解压后 chunk 内找 § ----------
print("\n[3] decompressed chunks containing U+00A7")
tot = 0
for sub in ("region", "entities"):
    root = os.path.join(OV, sub)
    for f in sorted(glob.glob(os.path.join(root, "*.mca"))):
        cnt = 0
        for cx, cz, raw in scan_region.chunks(f):
            txt = raw.decode("utf-8", "ignore")
            k = txt.find("\u00a7")
            while k >= 0:
                print("   %s/%s chunk[%d,%d] @%d: %r" % (sub, os.path.basename(f), cx, cz, k,
                                                         txt[max(0, k - 70):k + 90]))
                cnt += 1
                k = txt.find("\u00a7", k + 1)
        if cnt:
            print("   -> %s/%s : %d" % (sub, os.path.basename(f), cnt))
            tot += cnt
print("   total § occurrences in chunks:", tot)
