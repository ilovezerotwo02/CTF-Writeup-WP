import sys, os, zlib, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\orphanchunk2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")
    OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
DIM = os.path.join(SAVE, "dimensions", "minecraft", "overworld")
KW = [b"ISCTF", b"flag", b"Part", b"ConGratu", b"Your_Own", b"C0mpl", b"on5_", b"morse", b"base32"]

tot = 0
hits = 0
for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        raw = open(os.path.join(d, fn), "rb").read()
        sectors = len(raw)//4096
        used = [False]*sectors; used[0] = used[1] = True
        cnt_ref = 0
        for i in range(1024):
            v = int.from_bytes(raw[i*4:i*4+4], "big")
            if v == 0: continue
            st, c = v >> 8, v & 0xFF
            if c == 0: continue
            cnt_ref += 1
            for s in range(st, min(st+c, sectors)): used[s] = True
        for s in range(sectors):
            if used[s]: continue
            blob = raw[s*4096:(s+1)*4096]
            if not any(blob): continue
            ln = int.from_bytes(blob[0:4], "big"); ct = blob[4]
            tag = "%s/%s s%d len=%d ct=%d" % (sub, fn, s, ln, ct)
            if not (0 < ln <= 16384 and ct in (1,2,3)):
                P("[SKIP-NOTCHUNK] " + tag); continue
            data = blob[5:5+ln]
            try:
                dec = (zlib.decompress(data, 16+zlib.MAX_WBITS) if ct == 1
                       else zlib.decompress(data) if ct == 2 else data)
            except Exception as e:
                P("[DECOMPFAIL] %s %s" % (tag, e)); continue
            tot += 1
            # 关键词
            found = [k.decode() for k in KW if k in dec]
            if found:
                hits += 1
                P("[KEYWORD %r] %s" % (found, tag))
            # 顶层键（安全解析）
            keys = None
            try:
                r = nbt.Reader(dec); t = r.u8(); nm = r.string()
                root = nbt.read_payload(r, t)
                if isinstance(root, dict): keys = sorted(root.keys())
            except Exception as e:
                keys = "PARSEFAIL:%s" % e
            # 该 chunk 的 xPos/zPos/Status/entities 数量
            info = ""
            try:
                if isinstance(root, dict):
                    info = " x=%s z=%s Status=%s ents=%s be=%s secs=%s" % (
                        root.get("xPos"), root.get("zPos"), root.get("Status"),
                        len(root.get("Entities", root.get("entities", []) or [])),
                        len(root.get("block_entities", []) or []),
                        len(root.get("sections", []) or []))
            except Exception:
                pass
            P("[CHUNK] %s  dec=%d  kw=%r%s" % (tag, len(dec), found, info))
            # 非空 sections 的方块名
            try:
                if isinstance(root, dict) and root.get("sections"):
                    names = set()
                    for sec in root["sections"]:
                        bs = sec.get("block_states") or {}
                        for p in (bs.get("palette") or []):
                            if isinstance(p, str): names.add(p)
                            elif isinstance(p, dict): names.add(p.get("") or p.get("id") or "?")
                    nz = sorted(n for n in names if n and n != "minecraft:air")
                    if nz: P("        non-air palette: %r" % nz)
            except Exception as e:
                P("        sec dump fail: %s" % e)

P("\nTOTAL orphan chunk blobs decoded: %d ; keyword hits: %d" % (tot, hits))
OUT.close()
