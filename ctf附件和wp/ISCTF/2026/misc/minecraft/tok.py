import sys, os, json, zlib, gzip, re, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\tok.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s+"\n")

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
TOK = ["ISCTF", "Part", "_Own", "ConGratu", "on5_", "C0mpl", "flag", "Your_Own"]

# ---- A. 树结构 ----
P("="*70); P("A. full tree of save")
for root, dirs, files in os.walk(SAVE):
    rel = os.path.relpath(root, SAVE)
    for f in sorted(files):
        p = os.path.join(root, f)
        P("  %-70s %10d" % (os.path.join(rel, f), os.path.getsize(p)))

# ---- B. 全部 NBT 字符串（region + entities + dat + player） ----
def walk_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, path+"/"+str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, path+"[%d]"%i)
    elif isinstance(obj, str):
        yield path, obj

P(""); P("="*70); P("B. region/entities string scan (all NBT strings)")

regions = []
for dim in ("overworld",):
    for kind in ("region", "entities"):
        d = os.path.join(SAVE, "dimensions", "minecraft", dim, kind)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.endswith(".mca"):
                    regions.append((kind, os.path.join(d, f)))

hits = 0
allstrings = 0
for kind, path in regions:
    base = os.path.basename(path)
    try:
        ch = list(scan_region.chunks(path))
    except Exception as e:
        P("ERR", path, e); continue
    for cx, cz, raw in ch:
        if not raw: continue
        try:
            root = scan_region.nbt_reader_from_raw(raw)["value"]
        except Exception:
            continue
        for p_, s in walk_strings(root):
            allstrings += 1
            if any(t in s for t in TOK) or ("{" in s and "}" in s):
                P("  HIT %s [%d,%d] %s = %r" % (base, cx, cz, p_, s[:400]))
                hits += 1
P("total strings scanned:", allstrings, " hits:", hits)

# ---- C. 原始字节扫描（所有文件 + 整个 jar + 整个 zip 内 save 相关） ----
P(""); P("="*70); P("C. raw byte scan over every file in save")
for root, dirs, files in os.walk(SAVE):
    for f in files:
        p = os.path.join(root, f)
        try:
            d = open(p, "rb").read()
        except Exception:
            continue
        # 解压 mca 里的 chunk 再扫（zlib）
        blobs = [("raw", d)]
        if f.endswith(".mca"):
            try:
                for cx, cz, raw in scan_region.chunks(p):
                    if raw:
                        blobs.append(("chunk[%d,%d]" % (cx, cz), raw))
            except Exception:
                pass
        for tag, b in blobs:
            for t in TOK:
                if t.encode() in b:
                    i = b.index(t.encode())
                    P("  %s %s %s -> %r" % (os.path.relpath(p, SAVE), tag, t, b[max(0,i-40):i+120]))

# ---- D. jar 内所有 nbt/json/txt 字符串 ----
P(""); P("="*70); P("D. jar text/data entries with tokens")
JAR = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
if os.path.exists(JAR):
    z = zipfile.ZipFile(JAR)
    for n in z.namelist():
        if n.endswith("/"): continue
        low = n.lower()
        if not (low.endswith(".json") or low.endswith(".txt") or low.endswith(".nbt") or low.endswith(".mcfunction") or low.endswith(".snbt")):
            continue
        try:
            b = z.read(n)
        except Exception:
            continue
        for t in TOK:
            if t.encode() in b:
                i = b.index(t.encode())
                P("  JAR %s %s -> %r" % (n, t, b[max(0,i-50):i+150]))

OUT.close()
print("done")
