import sys, re
sys.stdout.reconfigure(encoding='utf-8')
s = open('dis.txt', encoding='utf-8', errors='replace').read().split('\n')
ad = [(int(l.split(':')[0], 16), l.strip()) for l in s if re.match(r'^1[0-9a-f]{8}:', l)]

# collect movabsq imm values in order with address
imms = []
for a, l in ad:
    m = re.search(r'movabsq\s+(-?0x[0-9a-f]+),', l)
    if m:
        v = int(m.group(1), 16) if m.group(1).startswith('0x') else -int(m.group(1)[1:], 16)
        imms.append((a, v & 0xFFFFFFFFFFFFFFFF))

# group consecutive (within 60 bytes) and try to build byte string
i = 0
seen = set()
while i < len(imms):
    j = i
    grp = [imms[i]]
    while j + 1 < len(imms) and imms[j + 1][0] - imms[j][0] < 80:
        j += 1
        grp.append(imms[j])
    if len(grp) >= 2:
        blob = b''.join(v.to_bytes(8, 'little') for _, v in grp)
        if b'ISCTF' in blob or b'flag' in blob or b'FLAG' in blob:
            print(hex(grp[0][0]), len(grp), blob)
        # also try to decode printable
        try:
            t = blob.decode('utf-8')
        except Exception:
            t = None
        if t and all(0x20 <= ord(c) < 0x7f or '\u4e00' <= c <= '\u9fff' for c in t) and len(set(t)) > 4:
            if grp[0][0] not in seen:
                seen.add(grp[0][0])
                print(hex(grp[0][0]), 'TEXT', repr(t))
    i = j + 1
