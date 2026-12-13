import sys, os, struct, zlib, gzip
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
p = os.path.join(B, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "entities", "r.-1.-1.mca")
d = open(p, "rb").read()
for i in range(1024):
    off = struct.unpack_from(">I", d, i*4)[0]
    if off == 0: continue
    start = (off >> 8) * 4096
    length = struct.unpack_from(">I", d, start)[0]
    ctype = d[start+4]
    payload = d[start+5:start+4+length]
    print(f"idx {i} chunk[{i%32},{i//32}] start={start} len={length} ctype={ctype} payload={len(payload)}")
    try:
        raw = gzip.decompress(payload) if ctype==1 else zlib.decompress(payload) if ctype==2 else payload
    except Exception as e:
        print("  decompress fail", e); continue
    print("  raw len", len(raw), "head", raw[:80])
    break
