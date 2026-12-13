import sys, itertools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 全 leet 穷举：P1 × P2 × P3 × 分隔符
P1s = ["ISCTF{ConGratu1ati", "ISCTF{Congratu1ati", "ISCTF{ConGratulati", "ISCTF{Congratulati"]
P2s = ["on5_On_C0mpleting", "on5_0n_C0mpleting", "ons_On_C0mpleting", "ons_0n_C0mpleting",
       "on5_On_Completing", "on5_0n_Completing", "ons_On_Completing", "ons_0n_Completing"]
P3s = ["Your_Own}", "Your_0wn}", "Y0ur_Own}", "Y0ur_0wn}", "your_Own}", "your_0wn}"]
seps = ["_", ""]

out = []
for a, b, c, s in itertools.product(P1s, P2s, P3s, seps):
    cand = a + b + s + c
    if cand not in out:
        out.append(cand)

with open(r"D:\桌面\笔记\src\isctf\misc\minecraft\allvar2.txt", "w", encoding="utf-8") as f:
    for i, c in enumerate(out, 1):
        f.write("%3d (%2d) %s\n" % (i, len(c), c))
print("total =", len(out))
print("length distribution:")
from collections import Counter
print(sorted(Counter(len(c) for c in out).items()))
print()
print("---- 44/45 字符的全部 ----")
for c in out:
    if len(c) in (44, 45):
        print("  (%2d) %s" % (len(c), c))
