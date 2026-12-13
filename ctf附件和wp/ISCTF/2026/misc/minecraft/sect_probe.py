import sys, os, glob, zlib, struct, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import scan_region as S

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\region"
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\sect_probe.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

fp = sorted(glob.glob(os.path.join(ROOT, "*.mca")))[0]
P("file:", os.path.basename(fp))
n = 0
for cx, cz, raw in S.chunks(fp):
    root = S.nbt_reader_from_raw(raw)
    if not isinstance(root, dict): continue
    P("\n=== chunk[%d,%d] top keys: %s" % (cx, cz, list(root.keys())))
    secs = root.get("sections") or root.get("sections")
    if not secs: continue
    P("  n sections:", len(secs))
    for s in secs[:3]:
        P("  section keys:", list(s.keys()))
        bs = s.get("block_states")
        if isinstance(bs, dict):
            P("    block_states keys:", list(bs.keys()))
            pal = bs.get("palette")
            P("    palette len:", len(pal) if pal else 0)
            if pal:
                P("    palette[0]:", pal[0])
                P("    palette[-1]:", pal[-1])
            data = bs.get("data")
            if data is not None:
                P("    data type:", type(data).__name__, "len:", len(data) if hasattr(data,'__len__') else '?')
                if isinstance(data, list) and data:
                    P("    data[0:4]:", data[:4])
        bi = s.get("biomes")
        if isinstance(bi, dict):
            P("    biomes keys:", list(bi.keys()))
    # 只处理第一个 chunk
    n += 1
    if n >= 1: break
OUT.close()
print("done")
