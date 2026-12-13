import sys, re
sys.stdout.reconfigure(encoding='utf-8')
D = 'dis.txt'
lines = open(D, encoding='utf-8', errors='replace').read().split('\n')

# collect all movabsq immediates with their addresses
imm = []
for l in lines:
    if 'movabsq' in l or 'movl	$0x' in l or 'movq	$0x' in l:
        m = re.match(r'([0-9a-f]+):.*?\$0x([0-9a-f]+)', l)
        if m:
            imm.append((int(m.group(1), 16), int(m.group(2), 16), l.strip()))

print('total imm', len(imm))

def asc(v, n):
    try:
        return v.to_bytes(n, 'little').decode('ascii')
    except Exception:
        return None

# look for ISCTF or flag-ish
targets = [b'ISCT', b'FLAG', b'flag', b'CTF{', b'isct']
for addr, v, src in imm:
    for n in (8, 4):
        if v >= 1 << (8 * n):
            continue
        b = v.to_bytes(n, 'little')
        for t in targets:
            if t in b:
                print('HIT', hex(addr), hex(v), n, b, '|', src)

# also 2 movs combined: just print all immediates whose bytes are all printable ascii len>=4
print('--- printable 8-byte movabsq ---')
seen = set()
for addr, v, src in imm:
    if v >= 1 << 64:
        continue
    b = v.to_bytes(8, 'little')
    if all(0x20 <= c < 0x7f for c in b) and len(set(b)) > 2:
        if b in seen:
            continue
        seen.add(b)
        print(hex(addr), b)
