import sys, math, collections
sys.stdout.reconfigure(encoding='utf-8')
d = open('ez_wuwa.exe', 'rb').read()
rd = d[0xece00:0xece00 + 0x1b38800]
B = 0x1000
prev = None
start = 0
out = []
for i in range(0, len(rd), B):
    b = rd[i:i + B]
    c = collections.Counter(b)
    e = -sum(v / len(b) * math.log2(v / len(b)) for v in c.values())
    hi = e > 7.5
    if prev is None:
        prev = hi
        start = i
    elif hi != prev:
        out.append((start, i, prev))
        prev = hi
        start = i
out.append((start, len(rd), prev))
for s, e, hi in out:
    print('%08x-%08x %s %d' % (s, e, 'HIGH' if hi else 'low ', e - s))
