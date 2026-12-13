import sys, os, json, re, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\struct.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"

# ---------- stats / advancements 全文 ----------
for rel in (r"players\stats\a01e3843-e521-3998-958a-f459800e4d11.json",
            r"players\advancements\a01e3843-e521-3998-958a-f459800e4d11.json"):
    p = os.path.join(SAVE, rel)
    P("\n===== %s (%d B) =====" % (rel, os.path.getsize(p)))
    P(open(p, encoding="utf-8").read())

# ---------- end.txt 结构编码尝试 ----------
ep = r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
raw = open(ep, encoding="utf-8").read()
lines = raw.split("\n")
P("\n===== end.txt: %d lines, %d chars =====" % (len(lines), len(raw)))

body = [l for l in lines[:96] if l.strip()]
P("body lines (1-96, non-empty): %d" % len(body))
lens = [len(l) for l in body]
P("lengths: %r" % lens)
P("lengths mod 26:", [x % 26 for x in lens])
P("lengths mod 95 +32:", "".join(chr(32 + x % 95) for x in lens))

P("\nfirst chars of body: %r" % "".join(l[0] for l in body if l))
P("last  chars of body: %r" % "".join(l[-1] for l in body if l))

# 每行非中文字符（标点）采集
punct = []
for l in body:
    ps = [c for c in l if not ("\u4e00" <= c <= "\u9fff")]
    punct.append(ps)
P("\nper-line non-CJK chars:")
for i, ps in enumerate(punct):
    P("  %2d len=%3d  %r" % (i, lens[i], "".join(ps)))

# 分句数（按 。！？）
sent = [len(re.findall(r"[。！？]", l)) for l in body]
P("\nsentence counts per line: %r" % sent)

OUT.close()
