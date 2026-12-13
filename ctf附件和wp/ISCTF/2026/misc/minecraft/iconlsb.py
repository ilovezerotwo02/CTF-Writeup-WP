import sys, os, zlib, struct, binascii
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\iconlsb.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

PTH = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\icon.png"
data = open(PTH, "rb").read()
P("file size:", len(data))
assert data[:8] == b"\x89PNG\r\n\x1a\n"

pos = 8
idat = b""
W = H = BD = CT = None
while pos < len(data):
    ln = struct.unpack(">I", data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]
    body = data[pos+8:pos+8+ln]
    crc = data[pos+8+ln:pos+12+ln]
    P("chunk %s len=%d crc=%s" % (typ.decode("latin1"), ln, binascii.hexlify(crc).decode()))
    if typ == b"IHDR":
        W, H, BD, CT = struct.unpack(">IIBB", body[:10])
        P("   IHDR: %dx%d bitdepth=%d colortype=%d compression=%d filter=%d interlace=%d"
          % (W, H, BD, CT, body[10], body[11], body[12]))
    if typ == b"IDAT":
        idat += body
    pos += 12 + ln

raw = zlib.decompress(idat)
P("decompressed IDAT:", len(raw), "bytes; expected rows:", H)
ch = {0:1, 2:3, 3:1, 4:2, 6:4}[CT]
stride = W * ch
P("channels:", ch, "stride:", stride, "expected total:", H*(stride+1))

# 反 filter
def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
    if pa <= pb and pa <= pc: return a
    if pb <= pc: return b
    return c

out = bytearray()
prev = bytearray(stride)
i = 0
filters = {}
for y in range(H):
    ft = raw[i]; i += 1
    filters[ft] = filters.get(ft, 0) + 1
    line = bytearray(raw[i:i+stride]); i += stride
    if ft == 1:
        for x in range(ch, stride): line[x] = (line[x] + line[x-ch]) & 0xFF
    elif ft == 2:
        for x in range(stride): line[x] = (line[x] + prev[x]) & 0xFF
    elif ft == 3:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
    elif ft == 4:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            c = prev[x-ch] if x >= ch else 0
            line[x] = (line[x] + paeth(a, prev[x], c)) & 0xFF
    out += line
    prev = line
P("filters used:", filters)
P("pixels bytes:", len(out))

# LSB 提取，按 RGB 各通道
bits_rgb = []
for byte in out:
    bits_rgb.append(byte & 1)
P("total LSB bits:", len(bits_rgb), "ones ratio: %.4f" % (sum(bits_rgb)/len(bits_rgb)))

def bits_to_bytes(bl):
    bs = bytearray()
    for k in range(0, len(bl) - 7, 8):
        v = 0
        for j in range(8): v = (v << 1) | bl[k+j]
        bs.append(v)
    return bytes(bs)

b = bits_to_bytes(bits_rgb)
P("\nfirst 64 bytes of LSB stream: %r" % b[:64])
P("hex: %s" % binascii.hexlify(b[:64]).decode())
P("head ascii: %r" % b[:64].decode("latin1"))
# 搜关键词
for kw in (b"ISCTF", b"flag", b"PK", b"\x89PNG", b"Part"):
    P("  kw %-8r positions: %s" % (kw, [m for m in range(len(b)) if b[m:m+len(kw)] == kw][:5]))

# 也按通道分离
for name, off in (("R", 0), ("G", 1), ("B", 2)):
    bl = [out[p+off] & 1 for p in range(0, len(out), ch)]
    bb = bits_to_bytes(bl)
    P("\n[%s] first 48: %r" % (name, bb[:48]))
    for kw in (b"ISCTF", b"flag"):
        hits = [m for m in range(len(bb)) if bb[m:m+len(kw)] == kw]
        if hits: P("   [%s] kw %r at %s" % (name, kw, hits[:5]))
OUT.close()
print("done")
