#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Stage 1: repair wav with correct 548/589 bodies.
# Stage 2: protocol metadata never audited -> TCP ISN stream, session tokens, XOR combos.
import struct, binascii, base64, hashlib, numpy as np

VS = "/home/zerotwo/isctf4/vs"
PCAP = VS + "/chal.pcapng"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s)

# ---------- repair wav ----------
w = bytearray(open(VS + "/out.wav", "rb").read())
P("orig wav len", len(w))
BODY = 52683
for cid in (548, 589):
    fixed = open(VS + "/fix_%d.bin" % cid, "rb").read()
    P("fix_%d len %d" % (cid, len(fixed)))
    off = 44 + cid * BODY
    old = bytes(w[off:off+BODY])
    ndiff = sum(1 for a, b in zip(old, fixed) if a != b)
    P("  offset %d  differing bytes %d / %d  (%.2f%%)" % (off, ndiff, BODY, 100.0*ndiff/BODY))
    w[off:off+BODY] = fixed
open(VS + "/out2.wav", "wb").write(bytes(w))
P("wrote out2.wav", len(w))
# verify all 700 CRCs against new file
import pickle
st, chunks = pickle.load(open(VS + "/_chunks.pkl", "rb"))
bad = 0
for i in sorted(chunks):
    hdr = chunks[i][:28]
    declen = struct.unpack(">H", hdr[22:24])[0]
    crc = struct.unpack(">I", hdr[24:28])[0]
    body = bytes(w[44 + i*BODY: 44 + i*BODY + declen])
    if (binascii.crc32(body) & 0xFFFFFFFF) != crc:
        bad += 1; P("  CRC FAIL", i)
P("post-repair CRC failures:", bad)

# ---------- protocol metadata ----------
P("")
P("=== session tokens ===")
sid = "8FKiEuddRX_06hBAziLRSA"
tid = "99b032f7b6a894cc"
P("session_id", sid, "len", len(sid))
for pad in ("", "=", "==", "==="):
    try:
        d = base64.urlsafe_b64decode(sid + pad)
        P("  urlsafe pad=%-3r -> %d bytes %s" % (pad, len(d), d.hex()))
    except Exception as e:
        P("  urlsafe pad=%-3r FAIL %s" % (pad, e))
    try:
        d = base64.b64decode(sid + pad)
        P("  std     pad=%-3r -> %d bytes %s" % (pad, len(d), d.hex()))
    except Exception as e:
        P("  std     pad=%-3r FAIL %s" % (pad, e))

seed = 0x51A7C3D1
P("")
P("=== XOR / hash combinations with seed ===")
mats = {
 "seed_be": struct.pack(">I", seed),
 "seed_le": struct.pack("<I", seed),
 "tid_bytes": bytes.fromhex(tid),
 "sid_bytes": sid.encode(),
}
for k, v in mats.items():
    P("  %-10s %s" % (k, v.hex()))
keys = list(mats.values())
for i in range(len(keys)):
    for j in range(len(keys)):
        for op, fn in (("xor", lambda a, b: bytes(x ^ y for x, y in zip(a, (b * 64)[:len(a)]))),
                       ("add", lambda a, b: bytes((x + y) & 0xFF for x, y in zip(a, (b * 64)[:len(a)])))):
            try:
                r = fn(keys[i], keys[j])
            except Exception:
                continue
            pr = sum(1 for c in r if 32 <= c < 127) / max(1, len(r))
            if pr > 0.85 and any(ch.isalpha() for ch in r):
                P("  %-10s %s %-10s -> %s (printable %.2f)" % (list(mats)[i], op, list(mats)[j], r, pr))

# ---------- TCP ISN stream ----------
P("")
P("=== TCP ISN analysis ===")
def parse_pcapng(path):
    d = open(path, "rb").read(); off = 0; n = len(d); pkts = []
    while off + 12 <= n:
        bt = struct.unpack("<I", d[off:off+4])[0]
        bl = struct.unpack("<I", d[off+4:off+8])[0]
        if bl < 12 or off + bl > n: break
        body = d[off+8:off+bl-4]
        if bt == 6:
            caplen = struct.unpack("<I", body[12:16])[0]
            pkts.append(body[20:20+caplen])
        off += bl
    return pkts

def tcp(fr):
    if len(fr) < 34: return None
    if struct.unpack(">H", fr[12:14])[0] != 0x0800: return None
    ip = fr[14:]
    ihl = (ip[0] & 0xF) * 4
    tot = struct.unpack(">H", ip[2:4])[0]
    if ip[9] != 6: return None
    t = ip[ihl:tot]
    if len(t) < 20: return None
    sp, dp = struct.unpack(">HH", t[0:4])
    seq = struct.unpack(">I", t[4:8])[0]
    fl = t[13]
    return sp, dp, seq, fl

pkts = parse_pcapng(PCAP)
syn_c = []   # client SYN -> client ISN, dest port
syn_s = []   # server SYN-ACK -> server ISN
for fr in pkts:
    r = tcp(fr)
    if not r: continue
    sp, dp, seq, fl = r
    if fl & 0x02 and not (fl & 0x10):
        syn_c.append((dp, seq))
    elif (fl & 0x12) == 0x12:
        syn_s.append((sp, seq))
P("client SYNs", len(syn_c), " server SYN-ACKs", len(syn_s))
isn = [s for _, s in syn_c]
P("first 12 client ISN:", " ".join("%08x" % v for v in isn[:12]))
P("first 12 server ISN:", " ".join("%08x" % v for _, v in syn_s[:12]))
# flat bytes
b_le = b"".join(struct.pack("<I", v) for v in isn)
b_be = b"".join(struct.pack(">I", v) for v in isn)
for nm, bb in (("isn_le", b_le), ("isn_be", b_be)):
    P("  %s len %d" % (nm, len(bb)))
    for nd in (b"ISCTF", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG"):
        p = bb.find(nd)
        if p >= 0: P("    HIT", nm, nd, p)
    # xor with seed stream
    ks = (struct.pack(">I", seed) * (len(bb)//4 + 1))[:len(bb)]
    x = bytes(a ^ b for a, b in zip(bb, ks))
    pr = sum(1 for c in x if 32 <= c < 127)/len(x)
    P("    xor-seed printable %.3f head %s" % (pr, x[:32].hex()))
# ISN deltas - any structure?
dif = [(isn[i+1] - isn[i]) & 0xFFFFFFFF for i in range(len(isn)-1)]
P("ISN delta stats: min %08x max %08x  unique %d / %d" % (min(dif), max(dif), len(set(dif)), len(dif)))
# are ISNs from a LCG?
P("ISN low bit histogram:", {b: sum(1 for v in isn if v & 1 == b) for b in (0, 1)})

open(VS + "/_final1.txt", "w").write("\n".join(out))
