"""ISCTF 2026 Reverse - 蓝鲨checker
用法: python solve.py <path-to-attachment.apk>
从 APK 中读取 x86_64/libflagChecker.so，逆 Base64 + 4 字 XXTEA(19 轮, CBC) 还原 flag。
"""
import sys, io, base64, struct, zipfile

apk = sys.argv[1] if len(sys.argv) > 1 else "attachment.zip"
if apk.lower().endswith(".zip"):
    outer = zipfile.ZipFile(apk)
    inner = next(n for n in outer.namelist() if n.lower().endswith(".apk"))
    apk_bytes = outer.read(inner)
else:
    apk_bytes = open(apk, "rb").read()
so = zipfile.ZipFile(io.BytesIO(apk_bytes)).read("lib/x86_64/libflagChecker.so")

B64_FIRST = so[0x8de:0x8de + 32]     # 第一段 flag 的目标 base64
B64_TARGET = so[0x930:0x930 + 44]    # 第二段密文的目标 base64
first = base64.b64decode(B64_FIRST)   # b'C0NGr@duIat1on4_u_F1nd_'
iv0 = B64_FIRST[:16]                  # b'QzBOR3JAZHVJYXQx'
key = list(struct.unpack("<4I", first[:16]))
ct = base64.b64decode(B64_TARGET)     # 32 字节密文

M = 0xffffffff
DELTA = 0x9e3779b9
ROUNDS = 19                           # XXTEA: 6 + 52/4


def enc_block(v):
    v = list(v)
    for r in range(1, ROUNDS + 1):
        s = (r * DELTA) & M
        e = (s >> 2) & 3
        for i in range(4):
            y, z = v[(i + 1) & 3], v[(i - 1) & 3]
            mx = (((z >> 5) ^ ((y << 2) & M)) + (((y >> 3) ^ ((z << 4) & M)) & M)) & M
            v[i] = (v[i] + (mx ^ (((s ^ y) + (key[(e ^ i) & 3] ^ z)) & M))) & M
    return v


def dec_block(v):
    v = list(v)
    for r in range(ROUNDS, 0, -1):
        s = (r * DELTA) & M
        e = (s >> 2) & 3
        for i in range(3, -1, -1):
            y, z = v[(i + 1) & 3], v[(i - 1) & 3]
            mx = (((z >> 5) ^ ((y << 2) & M)) + (((y >> 3) ^ ((z << 4) & M)) & M)) & M
            v[i] = (v[i] - (mx ^ (((s ^ y) + (key[(e ^ i) & 3] ^ z)) & M))) & M
    return v


t = [0x11223344, 0x55667788, 0x99aabbcc, 0xddeeff00]
assert dec_block(enc_block(t)) == t, "XXTEA inverse mismatch"

plain = b""
for off in range(0, len(ct), 16):
    block = ct[off:off + 16]
    cur_iv = iv0 if off == 0 else ct[off - 16:off]   # CBC: 后续块 IV = 上一块密文
    v0 = dec_block(list(struct.unpack("<4I", block)))
    raw = struct.pack("<4I", *v0)
    plain += bytes(a ^ b for a, b in zip(raw, cur_iv))

second = plain[:24]
assert plain[24:] == b"\x08" * 8, "PKCS#7 padding mismatch: " + repr(plain)
flag = "ISCTF{" + first.decode() + second.decode() + "}"
assert len(flag) == 54
print("first  =", first.decode())
print("second =", second.decode())
print("pad    =", plain[24:].hex())
print("FLAG   =", flag)
