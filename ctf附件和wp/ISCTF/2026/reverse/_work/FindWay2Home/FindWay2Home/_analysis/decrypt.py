#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解密 Game.exrgss：AES-256-CBC / PKCS#7，密钥取自 RGSS103J.dll RVA 0xc680，IV 取自包头 offset16"""
import os, struct, sys
from Crypto.Cipher import AES

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXR = os.path.join(BASE, "Game.exrgss")
STUB = os.path.join(BASE, "RGSS103J.dll")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "payload.bin")

stub = open(STUB, "rb").read()
# .rdata: RVA 0xc000 -> file 0x9a00
KEY = stub[0x9a00 + (0xc680 - 0xc000):][:32]
print("KEY =", KEY.hex())

data = open(EXR, "rb").read()
magic = data[:8]
plain_len, cipher_len = struct.unpack_from("<II", data, 8)
iv = data[16:32]
print("magic =", magic, " plain_len =", plain_len, " cipher_len =", cipher_len, " filesize =", len(data))
print("IV =", iv.hex())
assert magic == b"EXRGSS\x00\x03", "magic mismatch"
assert len(data) == 32 + cipher_len and cipher_len % 16 == 0, "length mismatch"

cipher = AES.new(KEY, AES.MODE_CBC, iv)
plain = cipher.decrypt(data[32:32 + cipher_len])
pad = plain[-1]
print("PKCS#7 pad byte =", pad, " valid =", 1 <= pad <= 16 and plain[-pad:] == bytes([pad]) * pad)
plain = plain[:plain_len]
print("plaintext len =", len(plain), "(header said %d)" % plain_len)
print("first 96 bytes:", plain[:96].hex(" "))
print("first 96 ascii :", "".join(chr(c) if 32 <= c < 127 else "." for c in plain[:96]))

open(OUT, "wb").write(plain)
print("written ->", OUT)

# quick printable strings
import re
ss = [m.group().decode("latin1") for m in re.finditer(rb"[ -~]{5,}", plain)]
print("\n# printable strings:", len(ss))
for s in ss[:80]:
    print("  ", s[:120])
