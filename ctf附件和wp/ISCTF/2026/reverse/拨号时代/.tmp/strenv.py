import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

CAND = r'.tmp\apk\lib\arm64-v8a\libdial.so'
if not os.path.exists(CAND):
    for root, _, files in os.walk(r'.tmp\apk'):
        for f in files:
            if f.endswith('.so'):
                print('found so:', os.path.join(root, f))
    sys.exit(0)

b = open(CAND, 'rb').read()
print('libdial.so size', len(b))

for pat in (b'D6SE1', b'D6O1', b'D6PATCH', b'DIAL6', b'DIAL4', b'D6ENV', b'D5HOLD',
            b'D6KEY', b'D6SE', b'seal', b'envelope', b'pending', b'pending'):
    idx = [m.start() for m in re.finditer(re.escape(pat), b)]
    print('%-10s %d %s' % (pat.decode(), len(idx), [hex(i) for i in idx[:12]]))

print()
print('=== strings containing D6 / DIAL ===')
for m in re.finditer(rb'[ -~]{4,}', b):
    s = m.group()
    if b'D6' in s or b'DIAL' in s or b'dial' in s:
        print(hex(m.start()), s.decode('ascii', 'replace'))
