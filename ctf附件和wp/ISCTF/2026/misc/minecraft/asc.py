import sys, re, itertools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

p = r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
t = open(p, encoding="utf-8").read()

print("=== 1. end.txt 里所有 ASCII 可见字符按出现顺序 ===")
asc = [(i, c) for i, c in enumerate(t) if 0x20 <= ord(c) < 0x7F]
print("count =", len(asc))
print("串 =", "".join(c for _, c in asc))
print()
print("=== 2. 含 Part / part / flag / ISCTF 的行 ===")
for i, ln in enumerate(t.split("\n"), 1):
    if re.search(r"Part|part|flag|FLAG|ISCTF|Flag", ln):
        print("  L%-4d %s" % (i, ln))
print()
print("=== 3. § 行（99..133 步长2）正文全部 ===")
lines = t.split("\n")
for i in range(98, len(lines), 2):
    if i < len(lines) and "§" in lines[i]:
        print("  L%-4d %r" % (i+1, lines[i]))
print()
print("=== 4. 大小写/leet 全变体候选（重点：小写 g、On 的 O 大小写、Pl/completing） ===")
P1s = ["ISCTF{ConGratu1ati", "ISCTF{Congratu1ati", "ISCTF{ConGratulati"]
P2s = ["on5_On_C0mpleting", "on5_on_C0mpleting", "ons_On_C0mpleting", "ons_on_Completing",
       "ons_On_Completing", "on5_On_Completing"]
P3s = ["Your_Own}", "Your_0wn}", "your_Own}"]
seps = ["_", ""]
seen = []
for a in P1s:
    for b in P2s:
        for c in P3s:
            for s in seps:
                cand = a + b + s + c
                if cand not in seen:
                    seen.append(cand)
for k, c in enumerate(seen, 1):
    print("  %2d (%2d) %s" % (k, len(c), c))
print("\ntotal =", len(seen))
