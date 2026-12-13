import struct

import t20
import t23

for i, (cid, hint, tr, se) in enumerate(t20.RECS):
    pe = struct.unpack('<I', se[96:100])[0]
    for j, (cid2, hint2, tr2, se2) in enumerate(t20.RECS):
        ret, out40, _ = t23.run(se, hint2, pe)
        print('sess%d + hint%d -> %s %s' % (i, j, 'OK' if ret == 0x28 else hex(ret), out40.hex()[:32]))
