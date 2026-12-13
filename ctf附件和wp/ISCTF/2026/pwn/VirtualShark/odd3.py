#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Dig out the two anomalous chunks (548, 589): marker 0xCCE3, bad CRC.
import pickle, binascii, struct, re
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s)

conns = pickle.load(open(VS + "/_conns.pkl", "rb"))
P("conns", len(conns))

# find connections whose c2s mentions the anomalous ids
targets = {b"/api/chunk/8FKiEuddRX_06hBAziLRSA/548", b"/api/chunk/8FKiEuddRX_06hBAziLRSA/589"}
found = []
for ci, c in enumerate(conns):
    key, c2s, s2c = c[0], c[1], c[2]
    if any(t in c2s for t in targets):
        found.append((ci, key, c2s, s2c))
P("found conns", len(found))
for ci, key, c2s, s2c in found:
    P("--- conn", ci, "key", key)
    P("  c2s len", len(c2s), "head", repr(c2s[:120]))
    P("  s2c len", len(s2c))
    P("  s2c head", repr(s2c[:200]))
    P("  s2c tail", repr(s2c[-60:]))
    # locate RWV1
    p = s2c.find(b"RWV1")
    P("  RWV1 at", p)
    if p >= 0:
        hdr = s2c[p:p+28]
        P("  hdr", hdr.hex())
        P("  marker", hdr[22:24].hex())
        idx = struct.unpack(">I", hdr[14:18])[0]
        crc = struct.unpack(">I", hdr[24:28])[0]
        body = s2c[p+28:]
        P("  idx", idx, "crc_in_hdr", hex(crc), "body len", len(body))
        P("  crc(body)", hex(binascii.crc32(body) & 0xFFFFFFFF))
        P("  crc(first 52711)", hex(binascii.crc32(body[:52711]) & 0xFFFFFFFF))
        # dump
        open(VS + "/raw_%d.bin" % idx, "wb").write(s2c[p:])
        P("  dumped raw_%d.bin (%d bytes)" % (idx, len(s2c)-p))

# also dump via the parsed chunk for comparison
st, chunks = pickle.load(open(VS + "/_chunks.pkl", "rb"))
for i in (548, 589):
    b = chunks[i]
    P("parsed chunk", i, "hdr", b[:28].hex(), "len", len(b))
    body = b[28:]
    P("   crc(body)", hex(binascii.crc32(body) & 0xFFFFFFFF))
    # look for the correct-RIFF placement: is it in the middle of the wav?
    P("   body head", repr(body[:40]))
    P("   ISCTF in body?", body.find(b"ISCTF"))
    P("   printable ratio", sum(1 for c in body if 32 <= c < 127) / len(body))

open(VS + "/_odd3.txt", "w").write("\n".join(out))
