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
fw = apk.read('assets/dsp_handler.bin')
so = apk.read('lib/arm64-v8a/libdial.so')
dex = apk.read('classes.dex')
cls_sig = apk.read('assets/classes.sig')
der = open('priv.der', 'rb').read()
d6o1 = open('d6o1.bin', 'rb').read()
oaep_pt = open('oaep_pt.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).digest()

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
recs = []
for i in range(cnt):
    _cid = arch[off:off+16]; _hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    _tr = arch[off+40:off+40+tl]; _se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl
    recs.append((_cid, _hint, _tr, _se))
cid, hint, tr, se = recs[0]
pe = struct.unpack_from('<I', se, 96)[0]

ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
sha_diag = sha(diag); sha_der = sha(der)
sessnonce = se[16:48]; trnonce = tr[32:64]

# --- env4 key K (material) ---
env_nonce = se[pe+4:pe+16]
clen = struct.unpack_from('<H', se, pe+16)[0]
tag4 = se[pe+18:pe+34]
ct4 = se[pe+34:pe+34+clen]
K = sha(b'DIAL4-ENVELOPE' + b'\x00' + M + trnonce + sha(fw) + sha(tr))
aad4 = sha(se[:pe]) + sha(tr) + se[pe:pe+18]
pt = gcm_decrypt(K, env_nonce, ct4, tag4, aad4)
assert pt, 'env4 fail'
print('ENV4', pt.decode())

M32 = 0xffffffff


def enc(a, b):
    q = ((a * 0x24924925) & 0xffffffffffffffff) >> 32
    q = (q + ((a - q) >> 1)) & M32
    q >>= 2
    base = (a + q - q * 8) & M32
    A = (b * 0x9e37 + a * 0x6d2b + 0x1f3d) & M32
    v = ((A << ((base + 1) & 31)) & 0xfffe) | ((A & 0xffff) >> ((base ^ 0xf) & 31))
    v ^= 0xa73d
    if a & 1:
        v = ((v & 0xff) << 8) | ((v >> 8) & 0xff)
    return v & 0xffff


nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]
INV = {r: {enc(r, x): x for x in range(0x10000)} for r in range(24)}
SR = {e[0]: INV[e[0]][e[3]] for e in OBS + DOBS}
SRAM = b''.join(struct.pack('<H', SR[r]) for r in range(24))
LOST16 = SRAM[32:48]

p = 6 + struct.unpack_from('<H', d6o1, 4)[0]
nonce12 = d6o1[p:p+12]; p += 12
clen = struct.unpack_from('<H', d6o1, p)[0]; p += 2
ct = d6o1[p:p+clen-16]; tag = d6o1[p+clen-16:p+clen]


class Sink:
    def __init__(self, init16):
        self.m, self.cpu = t23.make()
        for a in (0x3040000, 0x3050000, 0x3070000):
            self.m.add(a, 0x100)
        self.ST, self.OUT, self.IN = 0x3040000, 0x3050000, 0x3070000
        self.m.wr(self.ST, 16, init16)

    def call(self, a, b):
        m, cpu = self.m, self.cpu
        m.wr(self.IN, 8, struct.pack('<II', a, b))
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0], cpu.X[1], cpu.X[2] = 0x93, self.ST, self.IN
        cpu.X[3], cpu.X[4] = 8, self.OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return m.rd(self.OUT, 8).to_bytes(8, 'little')

    def st(self):
        return self.m.rd(self.ST, 16).to_bytes(16, 'little')


H6 = {}
for iname, iv in (('hint', hint), ('zero', bytes(16)), ('lost', LOST16), ('M0', M[:16])):
    s = Sink(iv)
    ar = [s.call(o[0], o[1]) for o in OBS]
    st_a = s.st()
    dr = [s.call(o[0], o[1]) for o in DOBS]
    H6['diagout_' + iname] = b''.join(dr)
    H6['arcout_' + iname] = b''.join(ar[-4:])
    if iname == 'hint':
        H2STATE = st_a
H6['pairs'] = b''.join(struct.pack('<II', o[0], o[1]) for o in DOBS)
H6['pairsr'] = b''.join(struct.pack('<II', o[1], o[0]) for o in DOBS)
H6['allpairs'] = b''.join(struct.pack('<II', o[0], o[1]) for o in OBS)[:32]
H6['M'] = M
H6['K'] = K
H6 = {k: v for k, v in H6.items() if len(v) == 32}

H2 = {'hint': hint, 'lost': LOST16, 'M0': M[:16], 'M1': M[16:], 'cid': cid,
      'stA': H2STATE, 'sn0': sessnonce[:16], 'tn0': trnonce[:16]}
H2 = {k: v for k, v in H2.items() if len(v) == 16}

H3 = {'K': K, 'M': M, 'lost2': LOST16 * 2, 'shaS': sha(SRAM), 'sram16': SRAM[16:48],
      'pcap': bytes.fromhex('f5d0530466d7a88cd38408452eee7e1ddfd16d9470ed820d4b69dd4ba682b3b4'),
      'shaM': sha(M), 'snonce': sessnonce}

H4 = {'cid': cid, 'hint': hint, 'lost': LOST16, 'M0': M[:16], 'M1': M[16:]}
H4 = {k: v for k, v in H4.items() if len(v) == 16}

NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'K': K, 'shaS': sha(SRAM), 'lost2': LOST16 * 2}
H5 = {'opseq': struct.pack('<II', 180, 114), 'seqop': struct.pack('<II', 114, 180)}

print('pools h6=%d h2=%d h3=%d h4=%d non=%d h5=%d' % (len(H6), len(H2), len(H3), len(H4), len(NON), len(H5)))
tried = 0
for h5n, h5 in H5.items():
    for h6n, h6 in H6.items():
        for h2n, h2 in H2.items():
            for h4n, h4 in H4.items():
                for nn, nb in NON.items():
                    h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6)
                    for h3n, h3 in H3.items():
                        g = gate(h2, h3, h6, h4, h8)
                        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
                        tried += 1
                        if tag_of(key, nonce12, ct, aad) == tag:
                            print('*** HIT h5=%s h6=%s h2=%s h4=%s non=%s h3=%s' % (h5n, h6n, h2n, h4n, nn, h3n))
                            print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                            sys.exit(0)
print('tried', tried, 'miss')
