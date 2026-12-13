import sys, os, zlib, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\orphanent.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

DIM = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"
d = os.path.join(DIM, "entities")

for fn in sorted(os.listdir(d)):
    if not fn.endswith(".mca"): continue
    raw = open(os.path.join(d, fn), "rb").read()
    sectors = len(raw)//4096
    used = [False]*sectors; used[0] = used[1] = True
    for i in range(1024):
        v = int.from_bytes(raw[i*4:i*4+4], "big")
        if v == 0: continue
        st, c = v >> 8, v & 0xFF
        if c == 0: continue
        for s in range(st, min(st+c, sectors)): used[s] = True
    for s in range(sectors):
        if used[s]: continue
        blob = raw[s*4096:(s+1)*4096]
        if not any(blob): continue
        ln = int.from_bytes(blob[0:4], "big"); ct = blob[4]
        if not (0 < ln <= 16384 and ct == 2): continue
        try: dec = zlib.decompress(blob[5:5+ln])
        except Exception as e:
            P("[FAIL] %s s%d %s" % (fn, s, e)); continue
        try:
            r = nbt.Reader(dec); t = r.u8(); nm = r.string()
            root = nbt.read_payload(r, t)
        except Exception as e:
            P("[NBTFAIL] %s s%d %s" % (fn, s, e)); continue
        ents = root.get("Entities") or []
        P("\n=== %s sector %d : %d entities (dec %d B) ===" % (fn, s, len(ents), len(dec)))
        P("    root keys: %r" % sorted(root.keys()))
        for e in ents:
            eid = e.get("id")
            pos = e.get("Pos")
            P("  - id=%r Pos=%r" % (eid, pos))
            for k in ("CustomName", "CustomNameVisible", "Tags", "PersistenceRequired",
                      "Health", "item", "Item", "Motion", "Rotation", "Owner",
                      "TileX", "TileY", "TileZ", "Fuse", "HandItems", "ArmorItems",
                      "Invulnerable", "Silent", "Glowing", "NoAI", "VillagerData",
                      "Offers", "Brain", "equipment", "components"):
                if k in e:
                    v = e[k]
                    sv = json.dumps(v, ensure_ascii=False, default=str)
                    P("       %-20s = %s" % (k, sv[:600]))
            extra = [k for k in e.keys() if k not in
                     ("id","Pos","Motion","Rotation","UUID","DataVersion","CustomName",
                      "CustomNameVisible","Tags","PersistenceRequired","Health","Attributes")]
            if extra:
                P("       other keys: %r" % extra)
                for k in extra:
                    try:
                        sv = json.dumps(e[k], ensure_ascii=False, default=str)
                    except Exception:
                        sv = repr(e[k])
                    P("         %-18s = %s" % (k, sv[:400]))
OUT.close()
