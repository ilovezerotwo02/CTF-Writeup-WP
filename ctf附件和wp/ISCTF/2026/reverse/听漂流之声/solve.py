"""ISCTF 2026 Reverse - 听漂流之声
用法: python solve.py <听漂流之声-附件.zip>
不解出完整游戏、不实际打谱：从单文件 exe 内嵌的 ZIP 取出 Assembly-CSharp.dll，
按 GameController.FlagPlain() 的算法静态还原 flag。
"""
import sys, zipfile, io, struct, re

src = sys.argv[1] if len(sys.argv) > 1 else "听漂流之声-附件.zip"
outer = zipfile.ZipFile(src)
exe_name = next(n for n in outer.namelist() if n.endswith(".exe"))
exe = outer.read(exe_name)

# 单文件自解压版：PE 存根 + 内嵌 ZIP + 16 字节 trailer "OWRUNITY" + 长度
eocd = exe.rfind(b"PK\x05\x06")
_, _, _, _, cd_size, cd_off, comment_len = struct.unpack_from("<HHHHIIH", exe, eocd + 4)
arc_start = eocd - (cd_size + cd_off)
assert exe[arc_start:arc_start + 4] == b"PK\x03\x04"
inner = zipfile.ZipFile(io.BytesIO(exe[arc_start:eocd + 22 + comment_len]))
dll = inner.read("game/OldWorld_Data/Managed/Assembly-CSharp.dll")
print("内嵌 ZIP 条目:", len(inner.namelist()), " Assembly-CSharp.dll:", len(dll), "bytes")

# 以下两个数组来自 dnSpy 反编译 GameController.cs 的静态字段
# EchoSeed (32B) / FlagBlob (35B)；GetSecret() = EchoSeed[i] ^ (91 + 29*i)
EchoSeed = bytes([
    157, 120, 55, 38, 36, 109, 196, 252, 183, 124,
    169, 220, 58, 45, 104, 50, 106, 75, 132, 87,
    24, 121, 125, 224, 176, 41, 172, 89, 218, 209,
    253, 232])
FlagBlob = bytes([
    140, 89, 240, 216, 178, 220, 208, 130, 171, 1,
    234, 38, 168, 203, 152, 15, 64, 74, 2, 109,
    122, 61, 102, 131, 102, 244, 97, 172, 249, 139,
    133, 218, 87, 153, 46])

secret = bytes(x ^ ((91 + i * 29) & 255) for i, x in enumerate(EchoSeed))
plain = bytes((c ^ secret[i % len(secret)] ^ ((i * 7 + 3) & 255)) & 255
              for i, c in enumerate(FlagBlob))
flag = plain.decode("utf-8")
assert flag.startswith("ISCTF{") and flag.endswith("}")
print("secret =", secret.hex())
print("FLAG   =", flag)
