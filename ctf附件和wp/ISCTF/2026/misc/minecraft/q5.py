import sys, os, json, re, gzip, zlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
import nbt, scan_region

S = os.path.join(B, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "entities")
types = {}
names = []
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("CustomName", "id", "Item", "items", "book", "pages", "Name", "text", "Text1"):
                if k in ("CustomName", "Item", "items", "book", "pages", "Name", "text"):
                    if isinstance(v, (str, list)):
                        names.append((path + "/" + k, v))
            walk(v, path + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + f"[{i}]")

for fn in sorted(os.listdir(S)):
    p = os.path.join(S, fn)
    for cx, cz, raw in scan_region.chunks(p):
        try:
            d = nbt.read_payload(nbt.Reader(raw, 0), nbt.TAG_COMPOUND)
        except Exception as e:
            print("parse fail", fn, cx, cz, e); continue
        for ent in d.get("Entities", []):
            eid = ent.get("id", "?")
            types[eid] = types.get(eid, 0) + 1
            cn = ent.get("CustomName")
            tags = ent.get("Tags")
            if cn or tags:
                print(f"[{fn} {cx},{cz}] {eid}  CustomName={cn}  Tags={tags}")
            walk(ent, f"{eid}@{cx},{cz}")

print("\n=== entity types ===")
for k, v in sorted(types.items(), key=lambda x: -x[1]):
    print(f"{v:5d}  {k}")
print("\n=== name-ish strings (unique) ===")
seen = set()
for path, v in names:
    s = json.dumps(v, ensure_ascii=False)
    if s in seen: continue
    seen.add(s)
    print(f"{path}: {s}")
