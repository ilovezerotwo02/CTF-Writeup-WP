import sys, os, gzip, io, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\player_full.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
p = os.path.join(SAVE, "players", "data", "a01e3843-e521-3998-958a-f459800e4d11.dat")
root = nbt.load(p)

def show(v, ind=0, path=""):
    pad = "  " * ind
    if isinstance(v, dict):
        for k, vv in v.items():
            if isinstance(vv, (dict, list)):
                P(f"{pad}{k}:  ({type(vv).__name__} len={len(vv)})")
                show(vv, ind + 1, path + "/" + str(k))
            else:
                P(f"{pad}{k} = {vv!r}")
    elif isinstance(v, list):
        for i, vv in enumerate(v):
            if isinstance(vv, (dict, list)):
                P(f"{pad}[{i}]:")
                show(vv, ind + 1, path + f"[{i}]")
            else:
                P(f"{pad}[{i}] = {vv!r}")

P("=" * 70)
P("FULL PLAYER NBT:", p)
P("=" * 70)
show(root)

# 同时把整份 NBT 的所有字符串收集出来，逐个打印
P("\n" + "=" * 70)
P("ALL STRINGS IN PLAYER NBT")
P("=" * 70)
found = []
def walk(v):
    if isinstance(v, dict):
        for k, vv in v.items():
            if isinstance(k, str): found.append(k)
            walk(vv)
    elif isinstance(v, list):
        for vv in v: walk(vv)
    elif isinstance(v, str):
        found.append(v)
walk(root)
for s in found:
    P(repr(s))

# 让 nbt 模块把 bytes 也打印一下（written book 的 pages 可能是 raw json 字符串）
OUT.close()
