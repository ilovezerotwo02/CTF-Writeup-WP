# -*- coding: utf-8 -*-
import re, io, sys
src = io.open(sys.argv[1], encoding='utf-8', errors='ignore').read()
m = re.search(r'oo = \[(.*?)\]', src, re.S)
nums = [int(x, 16) for x in re.findall(r'0x[0-9a-fA-F]+', m.group(1))]
XK = int(re.search(r'iw\((\d+)\)', src).group(1))
oo = list(nums)
# qo = 298; do{...} while(--qo>=2)
qo = 298
while True:
    oo[qo] = (-oo[qo]) & 0xff
    oo[qo] = (((oo[qo] >> 2) | ((oo[qo] << 6) & 0xff)) - 182) & 0xff
    qo -= 1
    if qo < 2:
        break
# qo=297; do{oo[qo]=(oo[qo]-oo[qo-1])&0xff} while(--qo>=3)
qo = 297
while True:
    oo[qo] = (oo[qo] - oo[qo-1]) & 0xff
    qo -= 1
    if qo < 3:
        break
# qo=1..297
for qo in range(1, 298):
    t = ((oo[qo] + 114) & 0xff) + 23
    t &= 0xff
    oo[qo] = (((t << 1) & 0xff) | (t >> 7)) & 0xff
po = ''
for qo in range(1, len(oo)-1):
    if qo % 7:
        po += chr(oo[qo] ^ XK)
print(po)
