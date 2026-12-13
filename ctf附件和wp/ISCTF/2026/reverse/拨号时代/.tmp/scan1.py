import os
import struct

base = 'apk'
targets = [b'D6O1', b'D6SE1', b'D6ENV', b'D6CODE', b'D6PATCH', b'DIAL4-ENVELOPE', b'ISCTF', b'flag', b'FLAG', b'D6UPD1']
for root, dirs, files in os.walk(base):
    for f in files:
        p = os.path.join(root, f)
        d = open(p, 'rb').read()
        for t in targets:
            i = d.find(t)
            if i >= 0:
                print('%-46s %-16s at %#x  ctx=%r' % (p, t.decode(), i, d[max(0, i - 8):i + 40]))

print('---- 信封接口.txt / 采集格式.txt / 许可协议与声明.txt ----')
for n in ('信封接口.txt', '许可协议与声明.txt'):
    p = os.path.join('apk/assets', n)
    print('=====', n)
    print(open(p, encoding='utf-8', errors='replace').read())
