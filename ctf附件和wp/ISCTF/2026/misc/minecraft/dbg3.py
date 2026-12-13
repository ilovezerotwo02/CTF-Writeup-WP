import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "region")
p = os.path.join(REG, "r.0.-1.mca")
print("path exists", os.path.exists(p), "size", os.path.getsize(p))
ch = list(scan_region.chunks(p))
print("chunks", len(ch), "first", ch[0][0], ch[0][1], len(ch[0][2]))
print("type of nbt_reader_from_raw:", scan_region.nbt_reader_from_raw)
r = scan_region.nbt_reader_from_raw(ch[0][2])
print("reader", type(r))
