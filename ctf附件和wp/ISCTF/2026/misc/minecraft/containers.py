import sys, os, glob, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import scan_region

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
OV = os.path.join(SAVE, "dimensions", "minecraft", "overworld")

# 收集所有方块实体
bes = []
for f in sorted(glob.glob(os.path.join(OV, "region", "*.mca"))):
    fn = os.path.basename(f)
    for cx, cz, raw in scan_region.chunks(f):
        d = scan_region.nbt_reader_from_raw(raw)
        if d is None:
            continue
        for be in d.get("block_entities", []) or []:
            be["_file"] = fn
            be["_chunk"] = (cx, cz)
            bes.append(be)

print("total block entities:", len(bes))

from collections import Counter
print(Counter(b.get("id") for b in bes).most_common())

# 1) 所有带非空 Items 的容器
print("\n" + "=" * 78)
print("[containers with non-empty Items]")
n = 0
for b in bes:
    items = b.get("Items") or []
    if not items:
        continue
    n += 1
    print("\n-- %s %s pos=%s slot_count=%d" % (b.get("id"), b.get("_file"), b.get("x"), len(items)))
    for it in items:
        print("     ", json.dumps(it, ensure_ascii=False)[:300])
print("containers with items:", n)

# 2) 全部 sign 完整内容
print("\n" + "=" * 78)
print("[all signs, full]")
for b in bes:
    if "sign" not in str(b.get("id")):
        continue
    print("\n-- %s %s pos=(%s,%s,%s)" % (b.get("id"), b.get("_file"), b.get("x"), b.get("y"), b.get("z")))
    for side in ("front_text", "back_text"):
        t = b.get(side)
        if not t:
            continue
        msgs = t.get("messages") or []
        clean = []
        for m in msgs:
            if isinstance(m, str):
                s = m
            elif isinstance(m, dict):
                s = json.dumps(m, ensure_ascii=False)
            else:
                s = str(m)
            clean.append(s)
        print("   %-10s %s" % (side, clean))

# 3) jukebox / 其他
print("\n" + "=" * 78)
print("[jukebox + misc]")
for b in bes:
    if b.get("id") in ("minecraft:jukebox",) or "RecordItem" in b:
        print("  ", json.dumps({k: v for k, v in b.items() if k != "_file"}, ensure_ascii=False)[:400])
