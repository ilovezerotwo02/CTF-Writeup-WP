import hashlib
import itertools
import struct
import zipfile

import t20
import t23

apk = zipfile.ZipFile('../拨号时代.apk')
z = apk
import io
snap = z.read('assets/pool.snapshot')
zs = zipfile.ZipFile(io.BytesIO(snap))
sesskey = bytes.fromhex(zs.read('session.key').decode().strip())

# baseline: sess0 ok
outs = {}
cid0, hint0, tr0, se0 = t20.RECS[0]
pe0 = struct.unpack('<I', se0[96:100])[0]
ret0, out40_0, _ = t23.run(se0, hint0, pe0)
print('base sess0 ret=%s' % ('OK' if ret0 == 0x28 else hex(ret0)))

M0 = out40_0[:32]
cands = {}
cands['h0'] = hint0
cands['h1'] = t20.RECS[1][1]
cands['h2'] = t20.RECS[2][1]
cands['M0_0'] = M0[:16]
cands['M0_1'] = M0[16:]
cands['o40_0'] = out40_0[:16]
cands['o40_16'] = out40_0[16:32]
cands['o40_24'] = out40_0[24:40]
cands['se0_16'] = se0[16:32]
cands['sk_0'] = sesskey[:16]
cands['sk_1'] = sesskey[16:]
cands['sha_diag'] = hashlib.sha256(apk.read('assets/diagnostic_trace.bin')).digest()[:16]
cands['M0sha'] = hashlib.sha256(M0).digest()[:16]

for i in (1, 2):
    cid, hint, tr, se = t20.RECS[i]
    pe = struct.unpack('<I', se[96:100])[0]
    for name, c in cands.items():
        for x3 in (pe, len(se)):
            r, o, _ = t23.run(se, c, x3)
            if r == 0x28:
                print('*** sess%d + %s (x3=%d) OK  out=%s' % (i, name, x3, o.hex()))
            else:
                print('    sess%d + %-9s x3=%-4d %s' % (i, name, x3, hex(r)))
