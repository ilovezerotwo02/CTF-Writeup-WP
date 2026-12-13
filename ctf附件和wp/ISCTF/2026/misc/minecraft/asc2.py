import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
t = open(p, encoding="utf-8").read()
lines = t.split("\n")
# 逐字符定位 ASCII 可见字符
print("=== ASCII 可见字符逐一定位 ===")
for ln, line in enumerate(lines, 1):
    s = [(i, c) for i, c in enumerate(line) if 0x20 <= ord(c) < 0x7F]
    if s:
        print("L%-4d %s" % (ln, "".join("%s@%d " % (c, i) for i, c in s)))
print()
print("=== 每行的 ASCII 部分拼接（按行） ===")
for ln, line in enumerate(lines, 1):
    s = "".join(c for c in line if 0x20 <= ord(c) < 0x7F)
    if s:
        print("L%-4d %r" % (ln, s))
