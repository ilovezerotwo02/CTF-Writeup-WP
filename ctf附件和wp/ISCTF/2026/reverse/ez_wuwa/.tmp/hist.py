import sys, collections
sys.stdout.reconfigure(encoding='utf-8')
d = open('ez_wuwa.exe', 'rb').read()
rd = d[0xece00:0xece00 + 0x1b38800]
sub = rd[0x2000:0x2000 + 0x200000]
c = collections.Counter(sub)
print('distinct', len(c), 'len', len(sub))
for v in range(0, 32):
    print(hex(v), c.get(v, 0))
print('...')
for v in range(240, 256):
    print(hex(v), c.get(v, 0))
print('expected ~8192 each')
