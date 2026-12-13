import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "region")

p = os.path.join(REG, "r.0.-1.mca")
for cx, cz, raw in scan_region.chunks(p):
    r = scan_region.nbt_reader_from_raw(raw)
    if r is None:
        continue
    try:
        root = nbt.read_payload(r, nbt.TAG_COMPOUND)
    except Exception as e:
        continue
    if (cx, cz) == (4, 30) or (cx, cz) == (1, 31):
        print("chunk", cx, cz, "root keys:", list(root.keys()))
        for k, v in root.items():
            if isinstance(v, list):
                print("  ", k, "list len", len(v))
                if v and isinstance(v[0], dict):
                    print("      first item keys:", list(v[0].keys()))
                    print("      ", json.dumps(v[0], ensure_ascii=False, default=str)[:600])
