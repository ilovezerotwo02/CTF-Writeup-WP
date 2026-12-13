import sys, os, gzip, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
sys.path.insert(0, B)
import nbt

R = os.path.join(B, "saves", "ISCTF")
targets = [
 r"data\minecraft\weather.dat",
 r"data\minecraft\world_clocks.dat",
 r"dimensions\minecraft\overworld\data\minecraft\world_border.dat",
 r"dimensions\minecraft\overworld\data\minecraft\chunk_tickets.dat",
 r"dimensions\minecraft\overworld\data\minecraft\raids.dat",
 r"dimensions\minecraft\the_end\data\minecraft\world_border.dat",
 r"dimensions\minecraft\the_end\data\minecraft\chunk_tickets.dat",
 r"dimensions\minecraft\the_end\data\minecraft\raids.dat",
]
for t in targets:
    p = os.path.join(R, t)
    print("="*70)
    print(t, os.path.getsize(p))
    try:
        obj = nbt.load(p)
        print(json.dumps(obj, ensure_ascii=False, default=str)[:1500])
    except Exception as e:
        print("ERR", type(e).__name__, e)
