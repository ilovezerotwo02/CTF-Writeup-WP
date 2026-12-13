import re, sys

rows = []
for ln in open('dsp_bytes.asm', encoding='utf-8', errors='replace'):
    m = re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}(\S+)\s*(.*)$', ln.rstrip('\n'))
    if m:
        rows.append((int(m.group(1), 16), m.group(2).strip().replace(' ', ''),
                     m.group(3), m.group(4).strip()))
print('parsed', len(rows), 'insns')

lo = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x10109b0
hi = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x1010b20
for a, bs, mn, ops in rows:
    if lo <= a < hi:
        print('%08x %-10s %-8s %s' % (a, bs, mn, ops))
