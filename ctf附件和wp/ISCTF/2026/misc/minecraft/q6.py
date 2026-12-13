import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
import nbt, scan_region

S = os.path.join(B, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "entities")
types = {}
named = []
nent = 0
for fn in sorted(os.listdir(S)):
    p = os.path.join(S, fn)
    for cx, cz, raw in scan_region.chunks(p):
        try:
            d = nbt.read_payload(nbt.Reader(raw), nbt.TAG_COMPOUND)
        except Exception as e:
            print("parse fail", fn, cx, cz, repr(e)); continue
        for ent in d.get("Entities", []):
            nent += 1
            eid = ent.get("id", "?")
            types[eid] = types.get(eid, 0) + 1
            cn = ent.get("CustomName")
            tags = ent.get("Tags")
            item = ent.get("item") or ent.get("Item")
            if cn or tags or item:
                named.append((fn, cx, cz, eid, cn, tags, item))

print("total entities:", nent)
print("\n=== types ===")
for k, v in sorted(types.items(), key=lambda x: -x[1]):
    print(f"{v:5d}  {k}")
print(f"\n=== entities with CustomName/Tags/item: {len(named)} ===")
for fn, cx, cz, eid, cn, tags, item in named:
    print(f"[{fn} {cx},{cz}] {eid}\n    CustomName={json.dumps(cn, ensure_ascii=False)}\n    Tags={tags}\n    item={json.dumps(item, ensure_ascii=False)[:300]}")
