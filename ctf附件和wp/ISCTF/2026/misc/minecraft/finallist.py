import sys, itertools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 三段原文（已逐字节验证）
P1 = "ISCTF{ConGratu1ati"
P2 = "on5_On_C0mpleting"
P3 = "Your_Own}"

# 生成"可信度排序"的候选：只有 leet 归一化与分隔符两个自由度
P1v = ["ISCTF{ConGratu1ati", "ISCTF{ConGratulations_", "ISCTF{ConGratu1ations_"]
P2v = ["on5_On_C0mpleting", "ons_On_C0mpleting", "on5_On_Completing", "ons_On_Completing"]
P3v = ["Your_Own}", "Your_0wn}", "your_Own}"]
# 拼接模板：{p1}{p2}{sep}{p3}
out = []
for a in P1v:
    for b in P2v:
        for c in P3v:
            for sep in ("_", ""):
                s = a + b + sep + c
                if s not in out:
                    out.append(s)

with open(r"D:\桌面\笔记\src\isctf\misc\minecraft\final_list.txt", "w", encoding="utf-8") as f:
    for i, s in enumerate(out, 1):
        f.write("%2d (%2d) %s\n" % (i, len(s), s))

print("total =", len(out))
for i, s in enumerate(out, 1):
    print("%2d (%2d) %s" % (i, len(s), s))
