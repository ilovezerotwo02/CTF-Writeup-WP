import sys, os, glob, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"

# ---------- 1) 玩家手持成书原文（含 § 原样） ----------
print("=" * 78)
print("[1] player inventory written_book")
for p in glob.glob(os.path.join(SAVE, "playerdata", "*.dat")) + glob.glob(os.path.join(SAVE, "players", "*.dat")):
    print("\n--", p, os.path.getsize(p))
    d = nbt.load(p)
    inv = d.get("Inventory", [])
    print("   Inventory slots:", len(inv))
    for it in inv:
        print("   slot", it.get("Slot"), it.get("id"), "count", it.get("count"))
        comp = it.get("components", {})
        if comp:
            print("   components keys:", list(comp.keys()))
            bk = comp.get("minecraft:written_book_content")
            if bk:
                print("   title:", bk.get("title"), "author:", bk.get("author"))
                for i, pg in enumerate(bk.get("pages", [])):
                    print("   PAGE %d %r" % (i, pg))

# ---------- 2) 全存档 region / entities 原始字节里找 § (UTF-8 \xc2\xa7) ----------
print("\n" + "=" * 78)
print("[2] scan region+entities raw bytes for U+00A7 / hex-looking payloads")
pats = [b"\xc2\xa7", b"\xa7", b"ISCTF", b"flag", b"Part", b"Your_Own", b"on5", b"C0mpleting"]
for root, sub in ((os.path.join(SAVE, "region"), "region"), (os.path.join(SAVE, "entities"), "entities")):
    for f in sorted(glob.glob(os.path.join(root, "*.mca"))):
        sz = os.path.getsize(f)
        data = open(f, "rb").read()
        hits = {}
        for pat in pats:
            n = data.count(pat)
            if n:
                hits[pat] = n
        print("  %-28s %10d B  hits=%s" % (os.path.basename(f) + " [" + sub + "]", sz,
                                           {k.decode('utf-8', 'replace'): v for k, v in hits.items()}))

# ---------- 3) 逐个 chunk 解压后再找 ----------
print("\n[3] scan decompressed chunks for U+00A7 and printable hex runs")
for root, sub in ((os.path.join(SAVE, "region"), "region"), (os.path.join(SAVE, "entities"), "entities")):
    for f in sorted(glob.glob(os.path.join(root, "*.mca"))):
        found = 0
        for cx, cz, raw in scan_region.chunks(f):
            if b"\xc2\xa7" in raw or b"\xc2\xa7" in raw.decode('utf-8', 'ignore').encode('utf-8'):
                # decode as utf8 and find contexts
                try:
                    txt = raw.decode('utf-8', 'ignore')
                except Exception:
                    continue
                idx = 0
                while True:
                    k = txt.find("\u00a7", idx)
                    if k < 0:
                        break
                    print("   %s chunk[%d,%d] @%d : %r" % (os.path.basename(f), cx, cz, k, txt[max(0, k - 60):k + 80]))
                    idx = k + 1
                    found += 1
        if found:
            print("   ->", os.path.basename(f), "total", found)
