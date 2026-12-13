import sys, itertools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\cand.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

P1 = "ISCTF{ConGratu1ati"          # 18, 命令方块 tellraw 原文
P2 = "on5_On_C0mpleting"           # 17, base32 明文去掉 "Part 2: " 前缀
P3 = "Your_Own}"                   # 9,  end.txt 18 个 § 码 hex
P2FULL = "Part 2: on5_On_C0mpleting"

P("P1 = %r  len=%d" % (P1, len(P1)))
P("P2 = %r  len=%d" % (P2, len(P2)))
P("P3 = %r  len=%d" % (P3, len(P3)))

P("\n=== 候选（P1 + P2 + sep + P3）===")
seps = ["", "_", "-"]
cands = []
for s in seps:
    f = P1 + P2 + s + P3
    cands.append(f)
    P("  sep=%-3r -> %r  len=%d" % (s, f, len(f)))

P("\n=== 其它可能的拼法 ===")
alts = [
    ("P1+P2+P3 无分隔",            P1 + P2 + P3),
    ("P1+P2+_+P3",                 P1 + P2 + "_" + P3),
    ("P1+_+P2+_+P3",               P1 + "_" + P2 + "_" + P3),
    ("P1+P2FULL+P3",               P1 + P2FULL + P3),
    ("P1+P2+_+P3 但 P3 前加_已含",  P1 + P2 + "__" + P3),
]
for name, f in alts:
    P("  %-28s %r  len=%d" % (name, f, len(f)))

P("\n=== 逐字符核对最终候选（无分隔符）===")
FINAL = P1 + P2 + P3
for i, ch in enumerate(FINAL):
    P("  %2d  %r  U+%04X" % (i, ch, ord(ch)))
P("\nFINAL = %s" % FINAL)
P("len   = %d" % len(FINAL))
P("substrings: 'ation5' at %d ; 'CompletingYour' at %d" % (
    FINAL.find("ation5"), FINAL.find("mpletingYour")))

with open(r"D:\桌面\笔记\src\isctf\misc\minecraft\flag.txt", "w", encoding="utf-8") as fh:
    fh.write(FINAL + "\n")
P("\n已写入 flag.txt")

OUT.close()
