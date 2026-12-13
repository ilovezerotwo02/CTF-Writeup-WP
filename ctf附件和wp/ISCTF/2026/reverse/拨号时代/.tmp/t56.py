import re
import zipfile

apk = zipfile.ZipFile('../拨号时代.apk')
fw = apk.read('assets/dsp_handler.bin')
so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex')
arsc = apk.read('resources.arsc')
am = apk.read('AndroidManifest.xml')

print('=== FW data seg 0x0..0x484 hex ===')
d = fw[:0x484]
for i in range(0, len(d), 16):
    chunk = d[i:i + 16]
    asc = ''.join(chr(c) if 32 <= c < 127 else '.' for c in chunk)
    print('%03x ' % i + ' '.join('%02x' % c for c in chunk) + '  ' + asc)

def strs(buf, lo, hi, minlen=5):
    out = []
    cur = []
    for c in buf[lo:hi]:
        if 32 <= c < 127:
            cur.append(chr(c))
        else:
            if len(cur) >= minlen:
                out.append(''.join(cur))
            cur = []
    if len(cur) >= minlen:
        out.append(''.join(cur))
    return out

print('=== .so strings with keywords ===')
kw = re.compile(r'catalog|index|operation|sequence|archive|entry|dial|D6|patch|slot|nonce|material|envelope', re.I)
seen = set()
for s in strs(so, 0, len(so), 5):
    if kw.search(s) and s not in seen:
        seen.add(s)
        print(repr(s))

print('=== dex strings with keywords ===')
seen = set()
for s in strs(dex, 0, len(dex), 4):
    if kw.search(s) and s not in seen:
        seen.add(s)
        print(repr(s))

print('=== arsc strings ===')
for s in strs(arsc, 0, len(arsc), 3):
    print(repr(s))

print('=== manifest strings ===')
for s in strs(am, 0, len(am), 3):
    print(repr(s))
