import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "region")

for f in sorted(os.listdir(REG)):
    if not f.endswith(".mca"):
        continue
    p = os.path.join(REG, f)
    for cx, cz, raw in scan_region.chunks(p):
        root = scan_region.nbt_reader_from_raw(raw)
        if not isinstance(root, dict):
            continue
        for be in (root.get("block_entities") or []):
            if isinstance(be, dict) and be.get("id") == "minecraft:jukebox":
                print("=" * 70)
                print("JUKEBOX", f, "chunk", (cx, cz), "pos", (be.get("x"), be.get("y"), be.get("z")))
                print(json.dumps(be, ensure_ascii=False, default=str))
