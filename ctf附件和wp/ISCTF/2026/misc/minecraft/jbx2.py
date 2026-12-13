import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "region")

def walk(n, path=""):
    if isinstance(n, dict):
        for k, v in n.items():
            yield from walk(v, path + "/" + str(k))
    elif isinstance(n, list):
        for i, v in enumerate(n):
            yield from walk(v, path + "[%d]" % i)
    else:
        yield path, n

TARGETS = {"minecraft:jukebox", "minecraft:vault", "minecraft:trial_spawner",
           "minecraft:decorated_pot", "minecraft:dispenser", "minecraft:beehive"}

for f in sorted(os.listdir(REG)):
    if not f.endswith(".mca"):
        continue
    p = os.path.join(REG, f)
    for cx, cz, raw in scan_region.chunks(p):
        r = scan_region.nbt_reader_from_raw(raw)
        if r is None:
            continue
        try:
            root = nbt.read_payload(r, nbt.TAG_COMPOUND)
        except Exception:
            continue
        bes = root.get("block_entities") or root.get("TileEntities") or []
        for be in bes:
            bid = be.get("id")
            if bid not in TARGETS:
                continue
            # only interesting ones: jukebox always, vault/trial with any non-default fields
            interesting = False
            keys = set(be.keys())
            if bid == "minecraft:jukebox":
                interesting = True
            if bid == "minecraft:vault" and ("shared_data" in keys or "server_data" in keys):
                interesting = True
            if bid == "minecraft:trial_spawner" and ("spawn_data" in keys or "normal_config" in keys or "ominous_config" in keys):
                interesting = True
            if interesting:
                print("=" * 70)
                print(bid, f, [cx, cz], be.get("x"), be.get("y"), be.get("z"))
                print(json.dumps(be, ensure_ascii=False, default=str)[:2500])
