import re, sys
sys.stdout.reconfigure(encoding='utf-8')
s = open('dis.txt', encoding='utf-8', errors='replace').read()
lo, hi = 0x1400f1000, 0x141b26000
# any occurrence of a literal 0x1400f1.. / 0x141.. value anywhere in text
pat = re.compile(r'0x(140[0-9a-f]{6,9})')
seen = {}
for m in pat.finditer(s):
    v = int('0x' + m.group(1), 16)
    if lo <= v < hi:
        ls = s.rfind('\n', 0, m.start()) + 1
        line = s[ls:s.find('\n', ls)].strip()
        seen.setdefault(line.split(':')[0], []).append(v)
print('lines referencing blob range:', len(seen))
for k, v in list(seen.items())[:30]:
    print(k, [hex(x) for x in v][:4])
# also check for the blob size constants
for c in ('0x1b24000', '0x1b23', '0x1b240', '28459008', '0x1b26'):
    print(c, s.count(c))
