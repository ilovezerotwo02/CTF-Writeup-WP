import sys, os, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
import nbt, scan_region

S = os.path.join(B, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "entities")
pat = re.compile(rb"ISCTF\{|ConGratu|Part ?[123]|flag", re.I)
for fn in sorted(os.listdir(S)):
    p = os.path.join(S, fn)
    print("="*70); print("ENTITIES", fn, os.path.getsize(p))
    n = 0
    for cx, cz, raw in scan_region.chunks(p):
        n += 1
        for m in pat.finditer(raw):
            a = max(0, m.start()-120); b = min(len(raw), m.end()+200)
            print(f"  hit chunk[{cx},{cz}] @{m.start()}")
            print("   ", raw[a:b].decode("utf-8", "replace").replace("\n", " "))
    print("  chunks:", n)
