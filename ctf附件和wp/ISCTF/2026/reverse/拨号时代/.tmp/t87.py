"""t87: use prologue-derived 16/32-byte processor state as the op 0x93 sink init.
Also add the outer envelope key K as a material candidate."""
import struct, hashlib, zipfile, sys, time
sys.path.insert(0, '.')
import arm64, t23, t20

D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
der = open('priv.der', 'rb').read()
M32 = 0xffffffff
sha = lambda *a: hashlib.sha256(b''.join(a)).digest()


def parse_arch():
    n = struct.unpack_from('<I', arch, 8)[0]
    off = 12; out = []
    for _ in range(n):
        cid = arch[off:off+16]; hint = arch[off+16:off+32]
        tl, sl = struct.unpack_from('<II', arch, off+32)
        tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
        off += 40 + tl + sl
        out.append((cid, hint, tr, se))
    return out


RECS = parse_arch()
cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
assert ret == 0x28, hex(ret)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
K_outer = sha(b'DIAL4-ENVELOPE\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
print('M', M.hex())
print('K_outer', K_outer.hex())


def prologue_states(x1, se):
    """Run fw 0xb4 prologue, return dict of state slices at sp+0x2040."""
    m = t20.make_cpu()
    ST = 0x3000000; BUF = 0x3010000
    m.add(ST, 0x100); m.add(BUF, 0x8000); m.add(0x2000000, 0x80000)
    m.wr(ST, 16, x1)
    m.wr(BUF, 0x8000, b'\0' * 0x8000)
    m.wr(BUF, len(se), se)
    cpu = arm64.CPU(m, t20.make_cpu().__dict__.get('prog', None) or arm64.parse(open('dsp.asm', encoding='utf-8').read()), 0x1010484)
    cpu.ret_sentinel = 0xdead0000
    cpu.SP = 0x2070000
    cpu.X = [0]*32
    cpu.X[0] = 0xb4; cpu.X[1] = ST; cpu.X[2] = BUF; cpu.X[3] = len(se)
    cpu.X[4] = 0x3001000; cpu.X[30] = 0xdead0000
    cpu.pc = 0x10105dc
    orig = cpu.exec_one

    def patched(mn, ops, addr):
        if addr == 0x10108d0:
            raise StopIteration
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=300000000)
    except StopIteration:
        pass
    finally:
        cpu.exec_one = orig
    base = cpu.SP + 0x2040
    blob = m.rd(base, 0x80).to_bytes(0x80, 'little')
    return {('pst%02x' % o): blob[o:o+16] for o in (0, 4, 8, 16, 20, 32, 48)}


class Sink:
    def __init__(self, init):
        self.m, self.cpu = t23.make()
        self.m.add(0x3040000, 0x100); self.m.add(0x3050000, 0x100); self.m.add(0x3070000, 0x100)
        self.ST = 0x3040000; self.OUT = 0x3050000; self.IN = 0x3070000
        self.m.wr(self.ST, 16, init)

    def call(self, inp):
        m, cpu = self.m, self.cpu
        m.wr(self.OUT, 8, bytes(8))
        cpu.SP = 0x2070000; cpu.X = [0]*32
        cpu.X[0] = 0x93; cpu.X[1] = self.ST; cpu.X[2] = self.IN
        cpu.X[3] = 8; cpu.X[4] = self.OUT
        cpu.X[30] = 0xdead0000; cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        return cpu.X[0] & M32, m.rd(self.OUT, 8).to_bytes(8, 'little')


INITS = {'hint': hint, 'zero': bytes(16), 'cid': cid, 'M0': M[:16], 'M1': M[16:],
         'sn0': sessnonce[:16], 'sn1': sessnonce[16:], 'sram32': SRAM[32:48],
         'K0': K_outer[:16], 'K1': K_outer[16:]}
try:
    INITS.update(prologue_states(hint, se))
    print('prologue states ok')
except Exception as e:
    print('prologue failed', repr(e))

H6 = {}
for nm, v in INITS.items():
    for order, obs in (('rnd', sorted(OBS, key=lambda e: e[0])), ('phys', list(OBS))):
        for swap in (0, 1):
            s = Sink(v)
            try:
                for e in obs:
                    a, b = (e[1], e[0]) if swap else (e[0], e[1])
                    s.call(struct.pack('<II', a, b))
                d = []
                for e in sorted(DOBS, key=lambda x: x[0]):
                    a, b = (e[1], e[0]) if swap else (e[0], e[1])
                    d.append(s.call(struct.pack('<II', a, b))[1])
                st = s.m.rd(s.ST, 16).to_bytes(16, 'little')
            except Exception as ex:
                continue
            H6['%s_%s_%d_dg' % (nm, order, swap)] = b''.join(d)
            H6['%s_%s_%d_st2' % (nm, order, swap)] = st + st
H6['M'] = M; H6['K'] = K_outer; H6['sessnonce'] = sessnonce; H6['trnonce'] = trnonce
H6['sram0'] = SRAM[:32]; H6['sram16'] = SRAM[16:48]
H6 = {k: v for k, v in H6.items() if len(v) == 32}
print('H6', len(H6))

H2 = {'hint': hint, 'cid': cid, 'M0': M[:16], 'M1': M[16:], 'zero': bytes(16),
      'sn0': sessnonce[:16], 'sn1': sessnonce[16:], 'sram32': SRAM[32:48],
      'K0': K_outer[:16], 'K1': K_outer[16:], 'sd0': sha_diag[:16]}
H4 = {'cid': cid, 'hint': hint, 'sn0': sessnonce[:16], 'zero': bytes(16),
      'M0': M[:16], 'sd0': sha_diag[:16], 'sram32': SRAM[32:48]}
H3 = {'M': M, 'K': K_outer, 'sessnonce': sessnonce, 'trnonce': trnonce,
      'sha_diag': sha_diag, 'sram0': SRAM[:32], 'sram16': SRAM[16:48],
      'zero32': bytes(32), 'fwsha': fwsha, 'trsha': trsha}
H5 = {'180_114': struct.pack('<II', 180, 114), '199_114': struct.pack('<II', 199, 114),
      '114_180': struct.pack('<II', 114, 180), '114_199': struct.pack('<II', 114, 199)}
NON = {'sessnonce': sessnonce, 'trnonce': trnonce, 'M': M, 'K': K_outer,
       'sha_diag': sha_diag, 'zero32': bytes(32)}

from aesgcm import AES
from gatetest import gate
R = 0xE1 << 120


def gmul(x, y):
    z = 0; v = y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z


def blocks(b):
    b = b + b'\x00' * ((-len(b)) % 16)
    return [int.from_bytes(b[i:i+16], 'big') for i in range(0, len(b), 16)]


def tag_of(key, nonce, ct, aad):
    a = AES(key)
    h = int.from_bytes(a.encrypt_block(bytes(16)), 'big')
    y = 0
    for blk in blocks(aad) + blocks(ct):
        y = gmul(y ^ blk, h)
    y = gmul(y ^ ((len(aad) * 8) << 64 | (len(ct) * 8)), h)
    ek = int.from_bytes(a.encrypt_block(nonce + b'\x00\x00\x00\x01'), 'big')
    return (y ^ ek).to_bytes(16, 'big')


d6 = open('d6o1.bin', 'rb').read()
rsalen = struct.unpack_from('<H', d6, 4)[0]
nonce12 = d6[6+rsalen:6+rsalen+12]
body = d6[6+rsalen+14:]
ct = body[:-16]; tag = body[-16:]
oaep_pt = bytes.fromhex('14a732c614c7ab19803842f0e0071659dccb6c4a9406aa3ef7eef42ae9da8d68')

t0 = time.time(); tried = 0; hits = []


def attempt(h2, h3, h4, h5, h6, non):
    global tried
    h8 = sha(b'D6PATCH\x00', non, sha_der, h2, h6)
    g = gate(h2, h3, h6, h4, h8)
    key = sha(b'DIAL6-OUTER\x00', oaep_pt, h2, h3, sha_diag, h6, g, h8)
    aad = b'D6ENV\x00' + h4 + h5 + sha_diag
    tried += 1
    return tag_of(key, nonce12, ct, aad) == tag


# stage A: fixed natural mapping x all h6 x h5
for n6, h6 in H6.items():
    for n5, h5 in H5.items():
        if attempt(hint, M, cid, h5, h6, sessnonce):
            hits.append((n6, n5)); print('HIT-A', hits[-1])
print('A tried', tried, 'hits', len(hits), '%.1fs' % (time.time() - t0))

# stage B: h3 also varies (K / M / sram) with h2=hint,h4=cid,non=sessnonce
for (n3, h3), (n6, h6), (n5, h5) in [(a, b, c) for a in H3.items() for b in H6.items() for c in H5.items()]:
    if attempt(hint, h3, cid, h5, h6, sessnonce):
        hits.append((n3, n6, n5)); print('HIT-B', hits[-1])
print('B tried', tried, 'hits', len(hits), '%.1fs' % (time.time() - t0))

# stage C: h2/h4/non also vary
if not hits:
    for (n2, h2), (n3, h3), (n4, h4), (n5, h5), (n6, h6), (nn, non) in [
        (a, b, c, d, e, f) for a in list(H2.items())[:12] for b in H3.items()
        for c in H4.items() for d in list(H5.items())[:2] for e in H6.items() for f in NON.items()]:
        if attempt(h2, h3, h4, h5, h6, non):
            hits.append((n2, n3, n4, n5, n6, nn)); print('HIT-C', hits[-1]); break
    print('C tried', tried, 'hits', len(hits), '%.1fs' % (time.time() - t0))
