import struct, hashlib, zipfile, sys, time
sys.path.insert(0, '.')
import t23
from aesgcm import AES, gcm_decrypt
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
assert ret == 0x28
M = out40[:32]
sha_diag = sha(diag); sha_der = sha(der)
sessnonce = se[16:48]; trnonce = tr[32:64]

env_nonce = se[pe+4:pe+16]
clen4 = struct.unpack_from('<H', se, pe+16)[0]
tag4 = se[pe+18:pe+34]; ct4 = se[pe+34:pe+34+clen4]
K = sha(b'DIAL4-ENVELOPE' + b'\x00' + M + trnonce + sha(fw) + sha(tr))
assert gcm_decrypt(K, env_nonce, ct4, tag4, sha(se[:pe]) + sha(tr) + se[pe:pe+18])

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


INITS = {'hint': hint, 'zero': bytes(16), 'lost': LOST16, 'M0': M[:16], 'M1': M[16:],
         's0': sessnonce[:16], 's1': sessnonce[16:], 't0': trnonce[:16], 't1': trnonce[16:],
         'sr0': SRAM[0:16], 'sr1': SRAM[16:32], 'hd0': SRAM[16:32], 'shd': sha_diag[:16],
         'sder': sha_der[:16], 'cid': cid}
SINK = {}
for iname, iv in INITS.items():
    s = Sink(iv)
    arc = [s.call(o[0], o[1]) for o in OBS]
    st_all = s.st()
    dr = [s.call(o[0], o[1]) for o in DOBS]
    SINK['diag24_' + iname] = b''.join(dr)
    SINK['diag20_' + iname] = b''.join(arc[-4:])
    SINK['st20_' + iname] = st_all
    SINK['st24_' + iname] = s.st()
SINK['h5_180_114'] = Sink(bytes(16)).call(180, 114)
SINK['h5_199_114'] = Sink(bytes(16)).call(199, 114)
SINK['h5_h_180'] = Sink(hint).call(180, 114)

S16 = {'hint': hint, 'cid': cid, 'lost': LOST16, 'M0': M[:16], 'M1': M[16:],
       's0': sessnonce[:16], 's1': sessnonce[16:], 't0': trnonce[:16], 't1': trnonce[16:],
       'sr0': SRAM[0:16], 'sr1': SRAM[16:32], 'zero': bytes(16), 'shd': sha_diag[:16],
       'sder': sha_der[:16], 'o0': out40[0:16], 'o1': out40[16:32]}
for k, v in SINK.items():
    if len(v) == 16 and k.startswith('st'):
        S16[k] = v
S32 = {'M': M, 'K': K, 'lost2': LOST16 * 2, 'shaS': sha(SRAM), 'shaM': sha(M),
       'snonce': sessnonce, 'tnonce': trnonce, 'shdiag': sha_diag, 'shfw': sha(fw),
       'shso': sha(so), 'shdex': sha(dex), 'clssig': cls_sig, 'sram0': SRAM[0:32],
       'sram16': SRAM[16:48], 'zero': bytes(32), 'oaep': oaep_pt, 'shder': sha_der,
       'o40a': out40[0:32], 'pcp': bytes.fromhex('f5d0530466d7a88cd38408452eee7e1ddfd16d9470ed820d4b69dd4ba682b3b4')}
for k, v in SINK.items():
    if len(v) == 32:
        S32[k] = v
S8 = {'opseq': struct.pack('<II', 180, 114), 'seqop': struct.pack('<II', 114, 180),
      'o199': struct.pack('<II', 199, 114), 's199': struct.pack('<II', 114, 199)}
for k, v in SINK.items():
    if len(v) == 8:
        S8[k] = v

print('pools', len(S16), len(S32), len(S8), flush=True)

R = 0xE1 << 120


def gmul(x, y):
    v = 0
    for i in range(127, -1, -1):
        if (y >> i) & 1:
            v ^= x
        if x & 1:
            x = (x >> 1) ^ R
        else:
            x >>= 1
    return v


def blocks(b):
    out = []
    for i in range(0, len(b), 16):
        c = b[i:i+16]
        out.append(int.from_bytes(c + bytes(16 - len(c)), 'big'))
    return out


def tagcheck(key, nonce, ct, aad, want):
    aes = AES(key)
    h = int.from_bytes(aes.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    lb = ((len(aad) * 8) << 64) | (len(ct) * 8)
    y = gmul(y ^ lb, h)
    ek = int.from_bytes(aes.encrypt_block(nonce + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big') == want


t0 = time.time()
tried = 0
NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'shaS': sha(SRAM), 'lost2': LOST16 * 2,
       'shd': sha_diag, 'zero': bytes(32), 's0x2': sessnonce[:16] * 2, 't0x2': trnonce[:16] * 2}
for h5n, h5 in S8.items():
    for h4n, h4 in S16.items():
        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
        for h2n, h2 in S16.items():
            for nn, nb in NON.items():
                h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2)
                for h6n, h6 in S32.items():
                    h8b = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6)
                    g = gate(h2, h6, h6, h4, h8b)
                    for h3n, h3 in S32.items():
                        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8b)
                        tried += 1
                        if tagcheck(key, nonce12, ct, aad, tag):
                            print('*** HIT h5=%s h4=%s h2=%s non=%s h6=%s h3=%s' % (h5n, h4n, h2n, nn, h6n, h3n))
                            print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                            sys.exit(0)
        print('  done h5=%s h4=%s tried=%d %.1fs' % (h5n, h4n, tried, time.time() - t0), flush=True)
print('tried', tried, 'miss', time.time() - t0)
