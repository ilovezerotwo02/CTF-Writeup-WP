import struct, hashlib, zipfile, sys, time, json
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
js = json.loads(gcm_decrypt(K, env_nonce, ct4, tag4, sha(se[:pe]) + sha(tr) + se[pe:pe+18]))
op, sq = js['operation'], js['sequence']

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

hx = lambda b: b.hex().encode()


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


# 16-byte pool
X16 = {'hint': hint, 'lost': LOST16, 'M0': M[:16], 'M1': M[16:], 'cid': cid,
       's0': sessnonce[:16], 's1': sessnonce[16:], 't0': trnonce[:16], 't1': trnonce[16:],
       'sr0': SRAM[0:16], 'sr1': SRAM[16:32], 'zero': bytes(16),
       'shd0': sha_diag[:16], 'sder0': sha_der[:16], 'o0': out40[0:16], 'o1': out40[16:32],
       'h0': sha(hint)[:16], 'kl0': SRAM[32:48]}
# sink-derived 16B
for iname, iv in (('hint', hint), ('zero', bytes(16)), ('lost', LOST16), ('M0', M[:16]), ('t0', trnonce[:16])):
    s = Sink(iv)
    arc = [s.call(o[0], o[1]) for o in OBS]
    st20 = s.st()
    dr = [s.call(o[0], o[1]) for o in DOBS]
    X16['st20_' + iname] = st20
    X16['st24_' + iname] = s.st()
    X16['d24_' + iname] = b''.join(dr)[16:32]
X16 = {k: v for k, v in X16.items() if len(v) == 16}

# hex6 pool: double-hex of 16B (relay.lua: collect(collect(R0)))
H6 = {}
for k, v in X16.items():
    H6['hh_' + k] = hx(hx(v))
# also single-hex families for safety
for k, v in X16.items():
    H6['h_' + k] = hx(v) * 2
H6['hh_cidtext'] = hx(hx(cid.hex().encode()))
H6['hh_lost_as_hex'] = hx(hx(LOST16))
H6['raw_M'] = M
H6['raw_K'] = K
H6 = {k: v for k, v in H6.items() if len(v) == 32}

H2 = {'hint': hint, 'lost': LOST16, 'M0': M[:16], 'M1': M[16:], 'cid': cid,
      's0': sessnonce[:16], 't0': trnonce[:16], 'zero': bytes(16)}
H2 = {k: v for k, v in H2.items() if len(v) == 16}
H4 = dict(H2)
H3 = {'M': M, 'K': K, 'lost2': LOST16 * 2, 'shaS': sha(SRAM), 'shaM': sha(M),
      'snonce': sessnonce, 'tnonce': trnonce, 'sram16': SRAM[16:48], 'sram0': SRAM[0:32]}
H5 = {'opseq': struct.pack('<II', op, sq), 'seqop': struct.pack('<II', sq, op)}
NON = {'sess': sessnonce, 'tr': trnonce, 'M': M, 'shaS': sha(SRAM), 'lost2': LOST16 * 2,
       'shd': sha_diag, 's0x2': sessnonce[:16] * 2}

R = 0xE1 << 120


def gmul(x, y):
    v = 0
    for i in range(127, -1, -1):
        if (y >> i) & 1:
            v ^= x
        x = ((x >> 1) ^ R) if (x & 1) else (x >> 1)
    return v


def blocks(b):
    o = []
    for i in range(0, len(b), 16):
        c = b[i:i+16]
        o.append(int.from_bytes(c + bytes(16 - len(c)), 'big'))
    return o


def tagcheck(key, aad):
    aes = AES(key)
    h = int.from_bytes(aes.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    y = gmul(y ^ (((len(aad) * 8) << 64) | (len(ct) * 8)), h)
    ek = int.from_bytes(aes.encrypt_block(nonce12 + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big') == tag


print('pools h6=%d h2=%d h3=%d h4=%d h5=%d non=%d' % (len(H6), len(H2), len(H3), len(H4), len(H5), len(NON)), flush=True)
t0 = time.time()
tried = 0
for h5n, h5 in H5.items():
    for h4n, h4 in H4.items():
        aad = b'D6ENV\x00' + h4 + h5 + sha_diag
        for h2n, h2 in H2.items():
            for nn, nb in NON.items():
                for h6n, h6 in H6.items():
                    h8 = sha(b'D6PATCH\x00' + nb + sha_der + h2 + h6)
                    for h3n, h3 in H3.items():
                        g = gate(h2, h3, h6, h4, h8)
                        key = sha(b'DIAL6-OUTER\x00' + oaep_pt + h2 + h3 + sha_diag + h6 + g + h8)
                        tried += 1
                        if tagcheck(key, aad):
                            print('*** HIT h5=%s h4=%s h2=%s non=%s h6=%s h3=%s' % (h5n, h4n, h2n, nn, h6n, h3n))
                            print('PT:', gcm_decrypt(key, nonce12, ct, tag, aad))
                            sys.exit(0)
print('tried', tried, 'miss', round(time.time() - t0, 1))
