import struct, sys
sys.stdout.reconfigure(encoding='utf-8')
d = open('ez_wuwa.exe', 'rb').read()
cands = [0x1b24000, 0x1b24000 - 0x1000, 0xf1000, 0x1b38800, 0x1b386f0, 0x1b25000, 0xef000]
for c in cands:
    b4 = struct.pack('<I', c)
    b8 = struct.pack('<Q', c)
    i4 = []
    st = 0
    while True:
        i = d.find(b4, st)
        if i < 0:
            break
        i4.append(i)
        st = i + 1
        if len(i4) > 12:
            break
    i8 = []
    st = 0
    while True:
        i = d.find(b8, st)
        if i < 0:
            break
        i8.append(i)
        st = i + 1
        if len(i8) > 12:
            break
    print(hex(c), 'u32:', [hex(x) for x in i4[:8]], 'u64:', [hex(x) for x in i8[:8]])
