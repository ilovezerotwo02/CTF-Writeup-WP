import sys, re, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
raw = open(P, "rb").read()
print("bytes:", len(raw))
print("BOM:", raw[:3] == b"\xef\xbb\xbf", "CRLF:", raw.count(b"\r\n"), "LF:", raw.count(b"\n"))

# 1) 逐行统计 § 个数
txt = raw.decode("utf-8")
lines = txt.split("\n")
print("lines:", len(lines))
sec = [(i+1, l.count("\u00a7")) for i, l in enumerate(lines) if "\u00a7" in l]
print("lines with section sign:", len(sec), "total signs:", sum(c for _, c in sec))
print("per-line counts:", [c for _, c in sec])
for i, c in sec:
    print("  L%03d n=%d %r" % (i, c, lines[i-1]))

# 2) 行尾空白
trail = [(i+1, len(l) - len(l.rstrip(" \t\u3000"))) for i, l in enumerate(lines) if l != l.rstrip(" \t\u3000")]
print("lines with trailing whitespace:", len(trail), trail[:40])

# 3) 裸 0xA7 的位置（非 \xc2\xa7）
pos = []
i = 0
while True:
    j = raw.find(b"\xa7", i)
    if j < 0: break
    if j > 0 and raw[j-1] == 0xc2:
        i = j + 1
        continue
    pos.append(j)
    i = j + 1
print("bare 0xA7 count:", len(pos))
for p in pos[:20]:
    print("   @%d ctx=%s" % (p, raw[max(0,p-8):p+8].hex()))

# 4) 全角空格 / 制表符 / 其他空白
for ch in ["\u3000", "\t", "\u00a0", "\u200b", "\ufeff"]:
    print("count %r = %d" % (ch, txt.count(ch)))

# 5) 每行首字符分布（正文 1-95）
body = [l for l in lines[:95] if l.strip()]
print("body non-empty lines:", len(body))
print("first chars:", "".join(l[0] for l in body))
print("last chars :", "".join(l[-1] for l in body))
