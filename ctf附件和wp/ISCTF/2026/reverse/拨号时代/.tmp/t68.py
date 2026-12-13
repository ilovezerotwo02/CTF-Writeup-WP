import struct, hashlib, zipfile, sys
sys.path.insert(0, '.')
import t23
from aesgcm import gcm_decrypt
from gcmtag import tag_of
from gatetest import gate

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()
sha_diag = sha(diag)
sha_der = sha(der)

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
for i in range(cnt):
    _cid = arch[off:off+16]; _hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    _tr = arch[off+40:off+40+tl]; _se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    if i == 0:
        cid, hint, tr, se = _cid, _hint, _tr, _se
        pe = struct.unpack_from('<I', se, 96)[0]

ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
sessnonce = se[16:48]
trnonce = tr[32:64]
lost16 = struct.pack('<8H', 0x6326, 0xaae7, 0x0e4a, 0xdfe1, 0x4e73, 0x81f6, 0xee20, 0x211b)

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]


class Sink:
    def __init__(self, init16):
        self.m, self.cpu = t23.make()
        for a in (0x3040000, 0x3050000, 0x3070000):
            self.m.add(a, 0x100)
        self.ST, self.OUT, self.IN = 0x3040000, 0x3050000, 0x3070000
        self.m.wr(self.ST, 16, init16)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, inp)
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0], cpu.X[1], cpu.X[2] = 0x93, self.ST, self.IN
        cpu.X[3], cpu.X[4] = 8, self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return cpu.X[0] & 0xffffffff, m.rd(self.OUT, 8).to_bytes(8, 'little')


def collect(init16, order, swap):
    s = Sink(init16)
    for (rnd, stim, port, cap) in order:
        a, b = (stim, rnd) if swap else (rnd, stim)
        s.call(struct.pack('<II', a, b))
    outs = []
    for (rnd, stim, port, cap) in DOBS:
        a, b = (stim, rnd) if swap else (rnd, stim)
        _, o = s.call(struct.pack('<II', a, b))
        outs.append(o)
    return b''.join(outs)


INITS = {
    'zero': bytes(16), 'hint': hint, 'cid': cid, 'Mlo': M[:16], 'Mhi': M[16:],
    'lost16': lost16, 'sesha16': sha(se[:pe])[:16], 'trsha16': sha(tr)[:16],
    'snonce16': sessnonce[:16], 'trnonce16': trnonce[:16],
}
ORDERS = {'phys': OBS, 'round': sorted(OBS, key=lambda x: x[0])}

hex6c = {}
for iname, iv in INITS.items():
    for oname, order in ORDERS.items():
        for swap in (False, True):
            k = '%s_%s_%s' % (iname, oname, 'sw' if swap else 'ns')
            hex6c[k] = collect(iv, order, swap)

for k, v in hex6c.items():
    print(k, v.hex())
assert all(len(v) == 32 for v in hex6c.values())

hex5 = struct.pack('<II', 180, 114)
assert d6o1[:4] == b'D6O1'
rsalen = struct.unpack_from('<H', d6o1, 4)[0]
p = 6 + rsalen
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]

NONCES = {'sess': sessnonce, 'tr': trnonce, 'shaM': sha(M), 'sesha': sha(se[:pe])}
H2 = {'hint': hint, 'cid': cid, 'Mlo': M[:16], 'Mhi': M[16:]}
H4 = {'cid': cid, 'hint': hint, 'lost16': lost16, 'Mlo': M[:16], 'Mhi': M[16:]}

tried = hits = 0
for h6n, h6 in hex6c.items():
    for h2n, h2 in H2.items():
        for h4n, h4 in H4.items():
            for h3n, h3 in (('M', M), ('h6', h6)):
                for nn, nb in NONCES.items():
                    h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6)
                    g = gate(h2, h3, h6, h4, h8)
                    key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                    aad = b'D6ENV\x00' + h4 + hex5 + sha_diag
                    tried += 1
                    if tag_of(key, nonce12, ct, aad) == tag:
                        hits += 1
                        print('*** HIT', h6n, h2n, h4n, h3n, nn)
                        print(gcm_decrypt(key, nonce12, ct, tag, aad))
print('tried', tried, 'hits', hits)
