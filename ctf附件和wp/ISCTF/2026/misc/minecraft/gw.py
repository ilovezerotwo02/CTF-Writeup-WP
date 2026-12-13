import sys, os, gzip, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"

def show(rel):
    p = os.path.join(ROOT, rel)
    print("\n=== %s (%d B) ===" % (rel, os.path.getsize(p)))
    d = nbt.load(p)
    print(json.dumps(d, ensure_ascii=False, default=str)[:2000])

show(r"dimensions\minecraft\the_end\data\minecraft\ender_dragon_fight.dat")
show(r"data\minecraft\random_sequences.dat")

print("\n=== gateways 是否是 0..19 的排列 ===")
d = nbt.load(os.path.join(ROOT, r"dimensions\minecraft\the_end\data\minecraft\ender_dragon_fight.dat"))
g = d.get("data", d).get("gateways")
print("gateways =", g, "n=", len(g), "sorted==range(20):", sorted(g) == list(range(20)))
