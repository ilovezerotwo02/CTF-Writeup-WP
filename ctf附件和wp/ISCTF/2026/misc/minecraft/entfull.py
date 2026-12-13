import sys, os, zlib, gzip, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\entities"

SUS = ("custom_name", "CustomName", "components", "lore", "item_name", "display",
       "Item", "BlockState", "item", "id", "text", "extra", "translate")

def walk(o, path="", out=None, depth=0):
    if out is None:
        out = []
    if depth > 12:
        return out
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v and not v.startswith("minecraft:") and len(v) > 2:
                out.append((path + "/" + str(k), "str", v))
            walk(v, path + "/" + str(k), out, depth + 1)
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i, out, depth + 1)
    return out

allents = []
for fn in sorted(os.listdir(ROOT)):
    if not fn.endswith(".mca"):
        continue
    p = os.path.join(ROOT, fn)
    for cx, cz, raw in scan_region.chunks(p):
        try:
            data = scan_region.nbt_reader_from_raw(raw)
        except Exception:
            continue
        for e in data.get("Entities", []):
            allents.append((fn, cx, cz, e))

print("total entities:", len(allents))
print("types:", collections.Counter(e.get("id", "?") for _, _, _, e in allents))

print("\n== every non-minecraft string in every entity ==")
seen = collections.Counter()
for fn, cx, cz, e in allents:
    for path, kind, v in walk(e):
        if any(s in path for s in SUS):
            seen[(e.get("id", "?"), path, v)] += 1

for (eid, path, v), n in sorted(seen.items()):
    if len(v) > 1:
        print("  %-28s %-42s %-30r x%d" % (eid, path, v[:60], n))
