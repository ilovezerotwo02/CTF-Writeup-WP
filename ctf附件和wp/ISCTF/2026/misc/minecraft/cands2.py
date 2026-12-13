import sys, itertools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

P1 = "ISCTF{ConGratu1ati"
P2 = "on5_On_C0mpleting"
P3 = "Your_Own}"

inner1 = P1[len("ISCTF{"):]          # ConGratu1ati
inner3 = P3[:-1]                     # Your_Own

seps = ["", "_"]
bodies = []
# 核心 body = inner1 + P2 [+sep] + inner3
for s1 in seps:
    for s2 in seps:
        bodies.append(inner1 + s1 + P2 + s2 + inner3)

# leet 变体
def vary(b):
    out = {b}
    out.add(b.replace("On", "0n"))
    out.add(b.replace("Own", "0wn"))
    out.add(b.replace("On", "0n").replace("Own", "0wn"))
    out.add(b.replace("C0mpleting", "Completing"))
    out.add(b.replace("ConGratu1ation5", "Congratulations"))
    out.add(b.replace("ConGratu1ation5", "Congratulations").replace("On", "on").replace("Own", "own"))
    return out

allb = []
for b in bodies:
    for v in vary(b):
        if v not in allb:
            allb.append(v)

cands = []
def add(tag, s):
    if s not in [c[1] for c in cands]:
        cands.append((tag, s))

# 主要形态：带 ISCTF{}
for b in allb:
    add("braced  " + ("_" if "_" in b else "plain "), "ISCTF{" + b + "}")
# 不带包裹
for b in allb[:4]:
    add("bare    ", b)

# 打印
lines = []
for i, (tag, s) in enumerate(cands, 1):
    lines.append("%2d  %-12s len=%-3d %s" % (i, tag, len(s), s))
txt = "\n".join(lines)
print(txt)
print("\ntotal: %d" % len(cands))
with open(r"D:\桌面\笔记\src\isctf\misc\minecraft\candidates.txt", "w", encoding="utf-8") as f:
    for tag, s in cands:
        f.write(s + "\n")
print("\nwrote candidates.txt (%d lines, one per line)" % len(cands))
