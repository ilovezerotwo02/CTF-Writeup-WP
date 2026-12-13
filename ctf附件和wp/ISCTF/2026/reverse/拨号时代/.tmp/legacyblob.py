"""重建 libdial.so 初始化器 0x14c6c 生成的 mmap 巨块（Lua 源码）—— 逐指令忠实复刻。"""
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')

SO = r'.tmp\apk\lib\arm64-v8a\libdial.so'
d = open(SO, 'rb').read()

def at(va, n):
    return d[va:va + n]

def cstr(va):
    s = d[va:]
    return s[:s.index(b'\0')]

ptrs = [0x60d6, 0x5bd9, 0x4dad, 0x644f, 0x635d, 0x67b2, 0x5be8, 0x4c8b]
strs = [cstr(p) for p in ptrs]
HEX = cstr(0x643e)

PAGE = 0x1000
buf = bytearray(PAGE)
M = 0xffffffff

w23 = 0xa5a50f0d
w9 = 0
w28 = w21 = w8 = 0
for i in range(8):
    s = strs[i]
    w28 = w9
    w21 = len(s)
    buf[w28:w28 + w21] = s
    w9 = (w28 + w21) & M
    w8 = 0
    while True:
        w10 = (w23 ^ ((w23 << 13) & M)) & M
        w8 = (w8 + 1) & M
        w11 = (w8 + w9) & M
        w10 = (w10 ^ (w10 >> 17)) & M
        w23 = (w10 ^ ((w10 << 5) & M)) & M
        idx = (w23 >> 8) & 0xf
        buf[w11] = HEX[idx]
        if w8 == 0x40:
            break
    w9 = (w28 + w21) & M
    w9 = (w9 + w8) & M          # +64
    w10 = (w9 + 1) & M
    w9 = (w9 + 2) & M
    buf[w10] = 0x0a

w41 = (w28 + w21) & M
w8 = (w41 + w8) & M             # base = w41 + 64

buf[w8 + 2:w8 + 18] = at(0x47fb, 16)
buf[w8 + 0x13:w8 + 0x1b] = at(0x6604, 8)
buf[w8 + 0x1b:w8 + 0x1f] = struct.pack('<I', 0x6b73616d)
buf[w8 + 0x20:w8 + 0x30] = at(0x4680, 16)
buf[w8 + 0x30:w8 + 0x40] = at(0x5478, 16)

x10 = w8 + 0x41
for off in (0xa0, 0xb0, 0xbf, 0x60, 0x70, 0x90, 0x80, 0x20, 0x30, 0x50, 0x40, 0x10, 0x00):
    buf[x10 + off:x10 + off + 16] = at(0x6f0d + off, 16)

end = (w8 + 0x110) & M
data = bytes(buf[:end])
open('.tmp/legacy_blob.bin', 'wb').write(data)
print('blob len =', len(data))
print('-' * 70)
sys.stdout.write(data.decode('utf-8', 'replace'))
print()
print('-' * 70)

# 抽 8 个命名槽的 64-hex 值
import re
txt = data.decode('utf-8', 'replace')
for m in re.finditer(r'([A-Za-z0-9.:_\[\] -]{6,24}?)\n([0-9a-f]{64})\n', txt):
    print('%-20s %s' % (m.group(1), m.group(2)))
