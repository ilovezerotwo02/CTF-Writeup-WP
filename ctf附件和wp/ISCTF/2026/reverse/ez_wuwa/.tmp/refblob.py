import re, sys
sys.stdout.reconfigure(encoding='utf-8')
s = open('dis.txt', encoding='utf-8', errors='replace').read()
lo, hi = 0x1400f1000, 0x141b26000
pat = re.compile(r'#\s*0x([0-9a-f]{9,11})\b')
hits = {}
for m in pat.finditer(s):
    v = int(m.group(1), 16)
    if lo <= v < hi:
        line_start = s.rfind('\n', 0, m.start()) + 1
        hits.setdefault(line_start, []).append(v)
print('refs into blob:', len(hits))
ks = sorted(hits)[:40]
for k in ks:
    line = s[k:s.find('\n', k)]
    print(line.strip()[:150])
