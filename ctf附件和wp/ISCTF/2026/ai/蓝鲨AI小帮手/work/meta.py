import os, re, glob, struct, zlib

D = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(D, "dl_*")))

def printable(bs, minlen=4):
    out = []
    cur = b""
    for b in bs:
        if 32 <= b < 127 or b in (9, 10, 13):
            cur += bytes([b])
        else:
            if len(cur) >= minlen:
                out.append(cur.decode("ascii", "replace"))
            cur = b""
    if len(cur) >= minlen:
        out.append(cur.decode("ascii", "replace"))
    return out

for f in files:
    data = open(f, "rb").read()
    name = os.path.basename(f)
    print("=" * 70)
    print(f"{name}  {len(data)} bytes")
    # tail beyond known end markers
    tail = b""
    if data[:2] == b"\xff\xd8":  # jpeg
        i = data.rfind(b"\xff\xd9")
        print(f"  JPEG EOI at {i}, bytes after EOI: {len(data) - i - 2}")
        tail = data[i + 2:]
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        i = data.rfind(b"IEND")
        print(f"  PNG IEND at {i}, bytes after: {len(data) - i - 8}")
        tail = data[i + 8:]
    elif data[:6] in (b"GIF87a", b"GIF89a"):
        i = data.rfind(b"\x3b")
        tail = data[i + 1:]
        print(f"  GIF trailer at {i}, bytes after: {len(tail)}")
    if tail:
        ts = printable(tail, 3)
        print(f"  TAIL[0:600]={tail[:600]!r}")
        if ts:
            print(f"  TAIL strings: {ts[:20]}")
    # all printable strings for svg/css/text
    if name.endswith((".svg", ".css")):
        print("  (text asset, skipping strings)")
        continue
    ss = printable(data, 8)
    hits = [s for s in ss if re.search(r"ISCTF|flag|FLAG|secret|token|auth|grant|system|root|ops_", s, re.I)]
    if hits:
        print(f"  SUSPECT strings ({len(hits)}):")
        for s in hits[:40]:
            print("    " + s[:200])
