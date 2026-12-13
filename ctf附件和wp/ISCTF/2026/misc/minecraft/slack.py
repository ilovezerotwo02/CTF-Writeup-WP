import sys, os, zlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\slack.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

DIM = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld"

# 1) 解压目录下所有 .zip / .jar / datapack 迹象
P("=" * 60)
P("STEP 1: any .zip anywhere under saves/")
base = r"D:\桌面\笔记\src\isctf\misc\minecraft"
for root, dirs, files in os.walk(base):
    for f in files:
        if f.lower().endswith((".zip", ".mcfunction", ".mcmeta")):
            P("  FOUND %s" % os.path.join(root, f))
P("  (done)")

# 2) chunk 头登记长度 vs 扇区内实际数据（slack bytes）
P("\n" + "=" * 60)
P("STEP 2: intra-sector slack after chunk payload")
for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d): continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        raw = open(os.path.join(d, fn), "rb").read()
        sectors = len(raw)//4096
        for i in range(1024):
            v = int.from_bytes(raw[i*4:i*4+4], "big")
            if v == 0: continue
            st, cnt = v >> 8, v & 0xFF
            if cnt == 0: continue
            blob = raw[st*4096:(st+cnt)*4096]
            ln = int.from_bytes(blob[0:4], "big")
            ct = blob[4]
            payload_end = 5 + ln
            capacity = cnt * 4096
            slack = capacity - payload_end
            if slack <= 0: continue
            tail = blob[payload_end:]
            nz = sum(1 for c in tail if c)
            cx, cz = i % 32, i // 32
            if nz:
                P("  [SLACK-NONZERO] %s/%s chunk(%d,%d) start=%d cnt=%d len=%d slack=%d nonzero=%d"
                  % (sub, fn, cx, cz, st, cnt, ln, slack, nz))
                nzp = [j for j, c in enumerate(tail) if c]
                P("      first nz at %d last at %d" % (nzp[0], nzp[-1]))
                P("      hex: %s" % tail[:96].hex())
                P("      asc: %r" % tail[:96])
            else:
                P("  [slack-zero]     %s/%s chunk(%d,%d) slack=%d" % (sub, fn, cx, cz, slack))
OUT.close()
