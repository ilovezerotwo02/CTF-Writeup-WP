import sys
sys.stdout.reconfigure(encoding='utf-8')
d = open('ez_wuwa.exe', 'rb').read()
rd = d[0xece00:0xece00 + 0x1b38800]
blob = rd[0x2000:0x1b26000]
print('blob len', len(blob), hex(len(blob)))
first = blob[:256]
print('first256 is perm:', sorted(first) == list(range(256)))
# check period 256
p = 256
same = sum(1 for i in range(len(blob) - p) if blob[i] == blob[i + p])
print('period256 match ratio', same / (len(blob) - p))
for per in (16, 32, 64, 128, 256, 512, 1024):
    same = sum(1 for i in range(0, min(len(blob) - per, 400000)) if blob[i] == blob[i + per])
    print('period', per, same / min(len(blob) - per, 400000))
