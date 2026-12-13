import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\entities"
print("exists:", os.path.isdir(ROOT))
print("files:", os.listdir(ROOT))

for fn in sorted(os.listdir(ROOT)):
    if not fn.endswith(".mca"):
        continue
    p = os.path.join(ROOT, fn)
    ch = list(scan_region.chunks(p))
    print("\n==", fn, "chunks:", len(ch))
    if not ch:
        continue
    cx, cz, raw = ch[0]
    print("  first:", cx, cz, "raw len", len(raw), raw[:16])
    r = scan_region.nbt_reader_from_raw(raw)
    data = nbt.read_payload(r, nbt.TAG_COMPOUND)
    print("  keys:", list(data.keys())[:12])
    ents = data.get("Entities")
    print("  Entities:", type(ents), len(ents) if ents is not None else None)
    if ents:
        print("  e0 keys:", list(ents[0].keys()))
