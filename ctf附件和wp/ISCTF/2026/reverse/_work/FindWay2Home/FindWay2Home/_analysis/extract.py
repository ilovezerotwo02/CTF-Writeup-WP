#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 EXRGSS payload：uint32 count + [uint16 name_len, name, uint32 data_len, data] 条目，导出为文件"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
p = open(os.path.join(HERE, "payload.bin"), "rb").read()
OUT = os.path.join(HERE, "extracted")
os.makedirs(OUT, exist_ok=True)

off = 0
count = struct.unpack_from("<I", p, off)[0]; off += 4
print("entry count =", count, " total payload =", len(p))
entries = []
for i in range(count):
    nlen = struct.unpack_from("<H", p, off)[0]; off += 2
    name = p[off:off + nlen]; off += nlen
    dlen = struct.unpack_from("<I", p, off)[0]; off += 4
    data = p[off:off + dlen]; off += dlen
    entries.append((name, data))
    print(f"  [{i:2d}] name_len={nlen:3d} data_len={dlen:7d}  {name.decode('latin1')!r}  head={data[:8].hex()}")
print("consumed =", off, " remaining =", len(p) - off)

for name, data in entries:
    fn = name.decode("latin1").replace("\\", "/")
    dst = os.path.join(OUT, fn)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(data)
print("\nextracted ->", OUT)
