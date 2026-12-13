import sys, os, zlib, struct, re, json, gzip
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ns.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
P("=== 1. 所有 chunk 解压字节里的 namespace:path 标识符（非 minecraft:）===")
ns = {}
pat = re.compile(rb"([a-z0-9_.\-]{2,32}):([a-z0-9_./\-]{2,64})")
total = 0
for tag in ("region", "entities", "poi"):
    d = os.path.join(ROOT, "dimensions", "minecraft", "overworld", tag)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        data = open(os.path.join(d, fn), "rb").read()
        for idx in range(1024):
            off = idx*4
            start = struct.unpack(">I", b"\x00"+data[off:off+3])[0]; cnt = data[off+3]
            if not start or not cnt: continue
            pos = start*4096
            if pos+5 > len(data): continue
            ln = struct.unpack(">I", data[pos:pos+4])[0]; ct = data[pos+4]
            raw = data[pos+5:pos+5+ln]
            try:
                dec = zlib.decompress(raw, 16+zlib.MAX_WBITS) if ct == 1 else zlib.decompress(raw)
            except Exception:
                continue
            total += 1
            for m in pat.finditer(dec):
                k = m.group(0).decode("latin1")
                ns[k] = ns.get(k, 0) + 1

P("chunks scanned: %d, distinct identifiers: %d" % (total, len(ns)))
nonmc = {k: v for k, v in ns.items() if not k.startswith("minecraft:")}
P("\n非 minecraft 命名空间标识符: %d" % len(nonmc))
for k, v in sorted(nonmc.items(), key=lambda x: -x[1]):
    P("  %-60s %d" % (k, v))

P("\n=== 2. 所有 .dat 里的 namespace ===")
for dirpath, _, files in os.walk(ROOT):
    for f in files:
        if not f.endswith(".dat") and not f.endswith(".dat_old"): continue
        p = os.path.join(dirpath, f)
        raw = open(p, "rb").read()
        try: dec = gzip.decompress(raw)
        except Exception:
            try: dec = zlib.decompress(raw)
            except Exception: dec = raw
        found = sorted({m.group(0).decode("latin1") for m in pat.finditer(dec)})
        nm = [x for x in found if not x.startswith("minecraft:")]
        P("  %-58s size=%-7d ids=%-4d non-mc=%r" % (os.path.relpath(p, ROOT), len(raw), len(found), nm[:12]))

P("\n=== 3. level.dat 全文 ===")
def rd(p):
    raw = open(p, "rb").read()
    try: return gzip.decompress(raw)
    except Exception: return raw
import importlib.util
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt
for f in ("level.dat", "level.dat_old"):
    P("--- %s ---" % f)
    d = nbt.load(os.path.join(ROOT, f))
    P(json.dumps(d, ensure_ascii=False, default=str)[:3000])

P("\n=== 4. jar 内 data/ 下是否有自定义 namespace 目录 ===")
import zipfile
jar = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(jar)
tops = sorted({n.split("/")[0] for n in z.namelist() if n and not n.startswith("META-INF")})
P("  jar 顶层目录: %r" % tops)
z.close()
OUT.close()
