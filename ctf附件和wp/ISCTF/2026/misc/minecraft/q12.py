import sys, os, struct, zlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\icon.png"
b = open(p, "rb").read()
print("size", len(b))
print("sig", b[:8])
off = 8
while off < len(b):
    if off + 8 > len(b):
        print("TRAILING at", off, b[off:].hex())
        break
    ln = struct.unpack(">I", b[off:off+4])[0]
    typ = b[off+4:off+8].decode("latin1")
    print(f"  chunk {typ} len={ln} at {off}")
    off += 12 + ln
    if typ == "IEND":
        print("after IEND offset", off, "remaining", len(b)-off)
        if len(b) > off:
            print("TRAILING BYTES:", b[off:][:200])
        break
