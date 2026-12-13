import hashlib
import struct

import t20
import t23

cid, hint, tr, se = t20.RECS[0]
pe = struct.unpack('<I', se[96:100])[0]
ret, out40, _ = t23.run(se, hint, pe)
print('ret', 'OK' if ret == 0x28 else hex(ret))
print('out40', out40.hex())
print('x22 =', hex(t23.CPU.X[22]) if False else '')
cpu = t23.CPU
for reg in (19, 20, 21, 22, 23, 24, 25, 26, 7, 9, 12, 14, 5):
    print('x%-2d = %08x' % (reg, cpu.X[reg]))
print('SP =', hex(cpu.SP))
# dump wide stack region
base = 0x2000000
blob = t23.MEM.rd(base, 0x70000)
blob = blob.to_bytes(0x70000, 'little')
# find printable ascii runs >= 8
import re
for m in re.finditer(rb'[ -~]{12,}', blob):
    print('%08x %s' % (base + m.start(), m.group()[:90]))
