import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
sys.path.insert(0, B)
import nbt, scan_region

R = os.path.join(B, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "entities")
found = 0
for fn in sorted(os.listdir(R)):
    p = os.path.join(R, fn)
    for cx, cz, raw in scan_region.chunks(p):
        try:
            d = scan_region.nbt_reader_from_raw(raw)
        except Exception:
            continue
        for e in (d.get("Entities") or []):
            if e.get("id") == "minecraft:chest_minecart":
                found += 1
                print("="*70)
                print(fn, "chunk", (cx,cz), "pos", e.get("Pos"))
                print(json.dumps(e, ensure_ascii=False, default=str)[:1500])
print("total chest_minecart:", found)
