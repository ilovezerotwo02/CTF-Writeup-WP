"""ISCTF 2026 Reverse - 蓝鲨checkcheck
用法: python solve.py
从 UPX 脱壳后的 libblueshark_check.so 的 .rodata 表反推 nativeCheck 要求的 26 字节。
若同目录存在脱壳产物 checkcheck_unpacked.so，则直接从中读取表并校验。
"""
import os, struct

TABLE = bytes.fromhex('a6c1d0e30239ff167edb7d0632e1eabad4ca7062f3075ec870ed')

# 可选：从脱壳后的 ELF 重新读取 .rodata:0xe350 的 26 字节，验证硬编码值
unpacked = 'checkcheck_unpacked.so'
if os.path.exists(unpacked):
    d = open(unpacked, 'rb').read()
    shoff = struct.unpack_from('<Q', d, 0x28)[0]
    shents = struct.unpack_from('<H', d, 0x3a)[0]
    shnum = struct.unpack_from('<H', d, 0x3c)[0]
    off = None
    for i in range(shnum):
        o = shoff + i * shents
        _, typ, _, addr, foff, size, _, _, _, _ = struct.unpack_from('<IIQQQQIIQQ', d, o)
        if addr and addr <= 0xe350 < addr + size:
            off = foff + (0xe350 - addr)
    if off is not None:
        t = d[off:off + 26]
        assert t == TABLE, 'rodata table mismatch'
        print('table read from', unpacked, '=', t.hex())

def rol8(v, n):
    n &= 7
    return ((v << n) | (v >> (8 - n))) & 255 if n else v & 255

# nativeCheck: 对每个 i (0..25)
#   r      = (i % 5) + 1
#   shift  = 8 * (i % 4)
#   x      = buf[i] ^ ((salt >> shift) & 0xff) ^ ((roundKey + 17*i) & 0xff)
#   要求 rol8(x, r) == TABLE[i]，逐字节 OR 累积必须为 0
# 逆运算：buf[i] = rol8(TABLE[i], 8-r) ^ ((salt>>shift)&0xff) ^ ((roundKey+17*i)&0xff)
PREFIX = b'ISCTF{'
solutions = []
for k in range(256):                      # roundKey 低字节（高字节不影响 dl）
    salt = [0] * 4
    for j in range(4):                    # 用前缀 i=0..3 解出 salt 的 4 个字节
        i = j
        r = (i % 5) + 1
        salt[j] = (rol8(TABLE[i], 8 - r) ^ PREFIX[i] ^ ((k + 17 * i) & 255)) & 255
    buf = bytes((rol8(TABLE[i], 8 - ((i % 5) + 1)) ^ salt[i % 4] ^ ((k + 17 * i) & 255)) & 255
               for i in range(26))
    # 交叉验证 i=4,5 必须得到 'F','{'，且 26 字节全部可打印
    if buf[:6] == PREFIX and all(32 <= c < 127 for c in buf):
        sval = salt[0] | salt[1] << 8 | salt[2] << 16 | salt[3] << 24
        solutions.append((k, sval, buf))

flags = sorted({b for _, _, b in solutions})
print('roundKey/salt candidates:', [(hex(k), hex(s)) for k, s, _ in solutions])
assert len(flags) == 1, flags
flag = flags[0].decode()
assert flag.startswith('ISCTF{') and flag.endswith('}') and len(flag) == 0x1a
print('FLAG =', flag)
