#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# CORRECT slicing: out.wav == concat(body[0..699]), body i at offset i*52683.
import struct, binascii, base64, hashlib, pickle, json
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s)

w = bytearray(open(VS + "/out.wav", "rb").read())
P("wav len", len(w))
BODY = 52683
st, chunks = pickle.load(open(VS + "/_chunks.pkl", "rb"))

def bodyoff(i):
    return i * BODY

# ---- verify slicing against pkl bodies ----
P("=== slice-vs-pkl consistency (before repair) ===")
mism = []
for i in sorted(chunks):
    b = chunks[i][28:]
    seg = bytes(w[bodyoff(i):bodyoff(i)+len(b)])
    if seg != b:
        mism.append(i)
P("chunks whose wav slice != pkl body:", mism)

# ---- CRC audit with correct offsets ----
P("=== CRC audit (correct offsets) ===")
bad = []
for i in sorted(chunks):
    hdr = chunks[i][:28]
    declen = struct.unpack(">H", hdr[22:24])[0]
    crc = struct.unpack(">I", hdr[24:28])[0]
    seg = bytes(w[bodyoff(i):bodyoff(i)+declen])
    real = binascii.crc32(seg) & 0xFFFFFFFF
    if real != crc:
        bad.append((i, declen, crc, real))
P("CRC failures:", [(i, "%08x/%08x" % (c, r)) for i, d, c, r in bad])

# ---- repair ----
for cid in (548, 589):
    fixed = open(VS + "/fix_%d.bin" % cid, "rb").read()
    off = bodyoff(cid)
    old = bytes(w[off:off+len(fixed)])
    nd = sum(1 for a, b in zip(old, fixed) if a != b)
    P("repair chunk %d at off %d: len %d, differing bytes %d (%.2f%%)" % (cid, off, len(fixed), nd, 100.0*nd/len(fixed)))
    w[off:off+len(fixed)] = fixed
open(VS + "/out2.wav", "wb").write(bytes(w))

P("=== post-repair CRC audit ===")
bad2 = []
for i in sorted(chunks):
    hdr = chunks[i][:28]
    declen = struct.unpack(">H", hdr[22:24])[0]
    crc = struct.unpack(">I", hdr[24:28])[0]
    seg = bytes(w[bodyoff(i):bodyoff(i)+declen])
    if (binascii.crc32(seg) & 0xFFFFFFFF) != crc:
        bad2.append(i)
P("post-repair CRC failures:", bad2 if bad2 else "NONE  -> wav is now 100% integral")

# ---- RIFF header check ----
P("=== RIFF ===")
P("magic", bytes(w[0:4]), "size", struct.unpack("<I", w[4:8])[0], "actual", len(w)-8)
P("fmt ", bytes(w[8:12]), "size", struct.unpack("<I", w[12:16])[0],
  "tag/ch/rate/br/align/bits", struct.unpack("<HHIIHH", w[20:36]))
P("data", bytes(w[36:40]), "size", struct.unpack("<I", w[40:44])[0], "actual avail", len(w)-44)

# ---- token decode ----
P("=== tokens ===")
sid = "8FKiEuddRX_06hBAziLRSA"
P("session_id len", len(sid), sid)
for pad in ("", "=", "==", "==="):
    pass
d = base64.urlsafe_b64decode(sid + "==")
P("urlsafe(sid+==) ->", d.hex(), len(d), "bytes")
tid = "99b032f7b6a894cc"
P("transfer_id hex ->", bytes.fromhex(tid))
# is tid = md5/sha of something with seed?
seed = 0x51A7C3D1
cands = {
 "seed_le": struct.pack("<I", seed), "seed_be": struct.pack(">I", seed),
 "seed_str": b"0x51A7C3D1", "seed_dec": b"1370003921",
 "b1uesh@rk": b"B1ueSh@rk", "B1ueSh@rk": b"B1ueSh@rk",
 "virtualshark": b"VirtualShark", "bit": b"bit", "1ch0": b"1ch0",
}
P("--- try transfer_id = first8(md5(x)) ---")
for k, v in cands.items():
    for tail in (b"", seed_bytes := struct.pack("<I", seed), struct.pack(">I", seed)):
        h = hashlib.md5(v + tail).hexdigest()
        if h[:16] == tid or h[16:] == tid:
            P("  MATCH md5(%s+%s) = %s" % (k, tail.hex(), h))
        h2 = hashlib.sha256(v + tail).hexdigest()
        if h2[:16] == tid:
            P("  MATCH sha256(%s+%s)" % (k, tail.hex()))
P("--- try session_id as urlsafe b64 of md5(x)[:16] or random ---")
for k, v in cands.items():
    h = hashlib.md5(v).digest()
    e = base64.urlsafe_b64encode(h).rstrip(b"=").decode()
    if e == sid: P("  MATCH session_id = b64(md5(%s))" % k)

open(VS + "/_final2.txt", "w").write("\n".join(out))
