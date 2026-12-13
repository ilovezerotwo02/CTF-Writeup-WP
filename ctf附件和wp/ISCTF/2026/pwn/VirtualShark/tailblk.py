#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tailblk.py -- dump the non-standard trailing block (type 0x00000005) in full
import struct, zlib, binascii
VS = "/home/zerotwo/isctf4/vs"
data = open(VS + "/chal.pcapng", "rb").read()
off = 40755268
blen = struct.unpack_from("<I", data, off+4)[0]
print("block @%d type=0x%08x len=%d" % (off, struct.unpack_from("<I", data, off)[0], blen))
raw = data[off:off+blen]
print("hexdump:")
for i in range(0, len(raw), 16):
    ch = raw[i:i+16]
    print("  %04x  %-47s  %s" % (i, " ".join("%02x" % b for b in ch),
          "".join(chr(b) if 32 <= b < 127 else "." for b in ch)))
print()
print("trailing len field:", struct.unpack_from("<I", data, off+blen-4)[0], "(should be %d)" % blen)
body = raw[8:-4]
print("body len", len(body))
print("body hex:", body.hex())
# try interpreting body as options
i = 0
while i + 4 <= len(body):
    code, ln = struct.unpack_from("<HH", body, i)
    if code == 0:
        print("  opt end at %d" % i); break
    pad = (4 - ln % 4) % 4
    val = body[i+4:i+4+ln]
    print("  opt code=%d (0x%04x) len=%d value=%r  hex=%s" % (code, code, ln, val, val.hex()))
    i += 4 + ln + pad
print()
print("=== as raw string / entropy ===")
print("printable frac", sum(1 for b in body if 32 <= b < 127)/len(body))
print("repr:", repr(body))
print("crc32(body)", "%08x" % (binascii.crc32(body) & 0xFFFFFFFF))
