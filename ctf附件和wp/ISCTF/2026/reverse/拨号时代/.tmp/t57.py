import zipfile

apk = zipfile.ZipFile('../拨号时代.apk')
so = apk.read('lib/arm64-v8a/libdial.so')

def strs(buf, lo, hi, minlen=4):
    out = []
    cur = []
    start = lo
    for i in range(lo, hi):
        c = buf[i]
        if 32 <= c < 127:
            if not cur:
                start = i
            cur.append(chr(c))
        else:
            if len(cur) >= minlen:
                out.append((start, ''.join(cur)))
            cur = []
    if len(cur) >= minlen:
        out.append((start, ''.join(cur)))
    return out

print('--- .rodata 0x45c0..0x76f0 ---')
for off, s in strs(so, 0x45c0, 0x76f0, 3):
    print('%#06x %r' % (off, s))
