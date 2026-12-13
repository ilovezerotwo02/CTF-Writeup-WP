import sys, zipfile, struct, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

P = r"E:\BaiduNetdiskDownload\ISCTF.zip"
data = open(P, "rb").read()
print("file size:", len(data))

# EOCD
i = data.rfind(b"PK\x05\x06")
print("EOCD at:", i, " trailing bytes after EOCD:", len(data) - (i + 22))
eocd = data[i:i+22]
(sig, disk, cddisk, n_disk, n_total, cdsize, cdoff, clen) = struct.unpack("<IHHHHIIH", eocd)
print("entries:", n_total, "cd size:", cdsize, "cd offset:", cdoff, "comment len:", clen)
print("comment:", data[i+22:i+22+clen])

z = zipfile.ZipFile(P)
print("zipfile namelist:", len(z.namelist()))
print("zip comment:", z.comment)

# per-entry extra fields, non-standard
weird = {}
for info in z.infolist():
    if info.extra:
        # parse extra header ids
        k = 0
        ids = []
        while k + 4 <= len(info.extra):
            tag, sz = struct.unpack("<HH", info.extra[k:k+4])
            ids.append((hex(tag), sz))
            k += 4 + sz
        weird.setdefault(tuple(ids), []).append(info.filename)
print("\n== distinct extra-field signatures ==")
for sig_, names in sorted(weird.items(), key=lambda x: -len(x[1])):
    print("  count=%-5d %s   e.g. %s" % (len(names), sig_, names[0]))

# local header vs central: check for prepended data / gaps
print("\n== scan for embedded archives / appended data ==")
for m in re.finditer(rb"PK\x05\x06", data):
    print("  EOCD-like at", m.start())
for m in re.finditer(rb"PK\x03\x04", data[-200000:]):
    pass

# check every local header offset is sane and reconstruct coverage
bad = 0
covered = bytearray(len(data))
for info in z.infolist():
    off = info.header_offset
    if data[off:off+4] != b"PK\x03\x04":
        bad += 1
        if bad < 5:
            print("  BAD local header at", off, info.filename)
    for j in range(off, min(off+30, len(data))):
        covered[j] = 1
print("bad local headers:", bad)

gaps = []
run = 0
for j, b in enumerate(covered[:cdoff]):
    if not b:
        run += 1
    else:
        if run > 200:
            gaps.append((j-run, run))
        run = 0
if run > 200:
    gaps.append((cdoff-run, run))
print("gaps > 200 bytes before central dir:", gaps[:20])

# any non-zero byte in gaps?
for start, ln in gaps[:10]:
    chunk = data[start:start+ln]
    nz = sum(1 for x in chunk if x)
    print("  gap at %d len %d nonzero %d  head=%r" % (start, ln, nz, chunk[:40]))
