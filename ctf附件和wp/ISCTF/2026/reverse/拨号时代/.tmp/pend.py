"""用 session.mask / keytab 槽位当 XOR 掩码，还原 pool.snapshot 里的 envelope.d6o1。"""
import itertools
import struct
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')

A = r'.tmp\apk'
zf = zipfile.ZipFile(A + r'\assets\pool.snapshot')
env = zf.read('envelope.d6o1')
print('envelope.d6o1 len=%d head=%s' % (len(env), env[:8].hex()))

blob = open('.tmp/legacy_blob.bin', 'rb').read()
MASK = bytes.fromhex('b0b406495d7c6d9fba1f3c77591c84cf')
SKEY = bytes.fromhex(zf.read('session.key').strip().decode())

NAMES = ['D6-KEYTAB v3', 'session.key[0]', 'session.key[1]', 'nightly:2f9a',
         'relay.slot', 'envelope.sealed', 'channel.hkdf', 'legacy.mode=off']
KT, pos = {}, 0
for nm in NAMES:
    pos += len(nm)
    KT[nm] = bytes.fromhex(blob[pos + 1:pos + 65].decode())
    pos += 66
for k, v in KT.items():
    print('  %-18s %s' % (k, v.hex()))

PADS = {'mask16': MASK, 'skey': SKEY}
PADS.update({'kt:' + k: v for k, v in KT.items()})

MAGICS = [b'D6O1', b'D6SE1', b'ENV4', b'DIALBK', b'{', b'ISCTF', b'"contents"', b'RLC2']


def score(b):
    return sum(1 for c in b if 32 <= c < 127 or c in (9, 10, 13))


best = []
for name, pad in PADS.items():
    for off in range(len(pad)):
        p = pad[off:] + pad[:off]
        out = bytes(a ^ b for a, b in zip(env, itertools.cycle(p)))
        s = score(out)
        best.append((s, name, off, out))
        for mg in MAGICS:
            if mg in out:
                print('*** MAGIC %s with pad=%s off=%d at %d' %
                      (mg, name, off, out.index(mg)))

best.sort(reverse=True, key=lambda x: x[0])
print('\ntop printable scores (len=%d):' % len(env))
for s, name, off, out in best[:5]:
    print('%3d %-22s off=%d  %s' % (s, name, off, out[:48].hex()))
    print('    %r' % out[:48])
