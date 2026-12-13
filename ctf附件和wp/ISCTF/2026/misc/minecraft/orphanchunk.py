import sys, os, zlib, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\orphanchunk.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
DIM = os.path.join(SAVE, "dimensions", "minecraft", "overworld")

def walk_strings(v, out, path=""):
    if isinstance(v, str):
        out.append((path, v))
    elif isinstance(v, dict):
        for k, vv in v.items():
            out.append((path + "/<key>", k))
            walk_strings(vv, out, path + "/" + str(k))
    elif isinstance(v, list):
        for i, vv in enumerate(v):
            walk_strings(vv, out, path + "[%d]" % i)

total_found = 0
for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        path = os.path.join(d, fn)
        raw = open(path, "rb").read()
        sectors = len(raw)//4096
        used = [False]*sectors
        used[0] = used[1] = True
        refs = {}
        for i in range(1024):
            v = int.from_bytes(raw[i*4:i*4+4], "big")
            if v == 0: continue
            st, cnt = v >> 8, v & 0xFF
            if cnt == 0: continue
            refs[(i % 32, i // 32)] = (st, cnt)
            for s in range(st, min(st+cnt, sectors)):
                used[s] = True
        free = [s for s in range(sectors) if not used[s]]
        if not free: continue

        P("\n===== %s/%s : %d free sectors =====" % (sub, fn, len(free)))
        # 对每个 free 扇区，若形如 [len:4][ctype:1][data] 则尝试解压
        for s in free:
            blob = raw[s*4096:(s+1)*4096]
            if not any(blob): continue
            ln = int.from_bytes(blob[0:4], "big")
            ctype = blob[4]
            P("  sector %d: len=%d ctype=%d" % (s, ln, ctype))
            if not (0 < ln <= 4096*4 and ctype in (1, 2, 3)):
                P("     -> not a chunk blob (skip)")
                # 还是打印前 200 字节可打印部分
                asc = "".join(chr(c) if 32 <= c < 127 else "." for c in blob[:200])
                P("     ascii: %s" % asc)
                continue
            data = blob[5:5+ln]
            try:
                if ctype == 1: dec = zlib.decompress(data, 16+zlib.MAX_WBITS)
                elif ctype == 2: dec = zlib.decompress(data)
                else: dec = data
            except Exception as e:
                P("     decompress fail: %s" % e)
                continue
            total_found += 1
            P("     DECOMPRESSED %d B" % len(dec))
            P("     head hex: %s" % dec[:48].hex())
            try:
                root = nbt.read_payload(nbt.Reader(dec), nbt.TAG_COMPOUND) if hasattr(nbt, "read_payload") else None
            except Exception:
                root = None
            if root is None:
                try:
                    r = nbt.Reader(dec)
                    tag = r.u8(); name = r.string()
                    root = nbt.read_payload(r, tag)
                    P("     root tag=%d name=%r" % (tag, name))
                except Exception as e:
                    P("     nbt parse fail: %s" % e)
                    asc = "".join(chr(c) if 32 <= c < 127 else "." for c in dec[:400])
                    P("     ascii: %s" % asc)
                    continue
            # 顶层键
            if isinstance(root, dict):
                P("     top keys: %r" % sorted(root.keys()))
                ss = []
                walk_strings(root, ss)
                P("     strings (%d):" % len(ss))
                for pth, sv in ss[:200]:
                    P("        %-50s %r" % (pth, sv))
            else:
                P("     root type %r" % type(root))

P("\n\nTOTAL orphan chunks decoded: %d" % total_found)
OUT.close()
