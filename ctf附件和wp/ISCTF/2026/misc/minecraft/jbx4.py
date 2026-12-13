import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "region")

TARGETS = {"minecraft:jukebox", "minecraft:vault", "minecraft:trial_spawner",
           "minecraft:decorated_pot", "minecraft:beehive"}

out = []
for f in sorted(os.listdir(REG)):
    if not f.endswith(".mca"):
        continue
    p = os.path.join(REG, f)
    for cx, cz, raw in scan_region.chunks(p):
        root = scan_region.nbt_reader_from_raw(raw)
        if not isinstance(root, dict):
            continue
        bes = root.get("block_entities") or []
        for be in bes:
            if not isinstance(be, dict):
                continue
            bid = be.get("id")
            if bid not in TARGETS:
                continue
            keys = sorted(be.keys())
            interesting = (bid == "minecraft:jukebox") or (bid == "minecraft:beehive")
            if bid == "minecraft:vault" and ("shared_data" in keys or "server_data" in keys):
                interesting = True
            if bid == "minecraft:trial_spawner" and ("spawn_data" in keys or "normal_config" in keys):
                interesting = True
            if interesting:
                out.append((bid, f, cx, cz, be.get("x"), be.get("y"), be.get("z"), keys, be))

print("interesting blocks:", len(out))
for bid, f, cx, cz, x, y, z, keys, be in out:
    print("=" * 72)
    print(bid, f, "chunk", (cx, cz), "pos", (x, y, z))
    print("  keys:", keys)
    print("  json:", json.dumps(be, ensure_ascii=False, default=str)[:1800])
