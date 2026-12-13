import struct, hashlib, zipfile, sys
sys.path.insert(0, '.')
import t23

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


D = '../'
apk = zipfile.ZipFile(D + '拨号时代.apk')
arch = apk.read('assets/backup_session.bin')
diag = apk.read('assets/diagnostic_trace.bin')

cnt = struct.unpack_from('<I', arch, 8)[0]
off = 12
for i in range(cnt):
    _hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    _tr = arch[off+40:off+40+tl]
    off += 40 + tl + sl
    if i == 0:
        hint, tr = _hint, _tr

nobs = struct.unpack_from('<I', tr, 12)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16 * i) for i in range(nobs)]
DOBS = [struct.unpack_from('<IIIH', diag, 16 + 16 * i) for i in range(4)]
ALL = OBS + DOBS
TARGET = [e[3] for e in ALL]     # captured values
ROUNDS = [e[0] for e in ALL]
STIMS = [e[1] for e in ALL]

print('rounds', ROUNDS)
print('targets', [hex(t) for t in TARGET])

# inverse tables: for each round value, map enc(round,X) -> X
INV = {}
for r in set(ROUNDS):
    d = {}
    for x in range(0x10000):
        d[enc(r, x)] = x
    INV[r] = d
TX = [INV[ROUNDS[i]][TARGET[i]] for i in range(len(ALL))]
print('target X =', [hex(v) for v in TX])

s = t23.make()
m, cpu = s
for a in (0x3040000, 0x3050000, 0x3070000):
    m.add(a, 0x100)
ST, OUT, IN = 0x3040000, 0x3050000, 0x3070000


def run_rounds(s0):
    m.wr(ST, 16, s0)
    xs = []
    for i in range(len(ALL)):
        m.wr(IN, 8, struct.pack('<II', ROUNDS[i], STIMS[i]))
        m.wr(OUT, 8, bytes(8))
        cpu.SP = 0x2070000
        cpu.X = [0] * 32
        cpu.X[0], cpu.X[1], cpu.X[2] = 0x93, ST, IN
        cpu.X[3], cpu.X[4] = 8, OUT
        cpu.X[30] = 0xdead0000
        cpu.pc = 0x1010484
        cpu.run(maxsteps=2000000)
        o = m.rd(OUT, 8).to_bytes(8, 'little')
        v = struct.unpack_from('<H', o, 4)[0]
        xs.append(INV[ROUNDS[i]].get(v))
    return xs


base = run_rounds(bytes(16))
print('base xs', [None if v is None else hex(v) for v in base])
if any(v is None for v in base):
    print('NONINVERTIBLE'); sys.exit(1)

# affine test with a random state
import random
random.seed(1)
rs = bytes(random.randrange(256) for _ in range(16))
rx = run_rounds(rs)
print('rand xs', [None if v is None else hex(v) for v in rx])
# predict via linearity: need basis runs anyway; do a quick 2-point test
s2 = bytes(a ^ b for a, b in zip(rs, bytes([1] + [0] * 15)))
s2x = run_rounds(s2)
ok = all(((base[i] ^ rx[i] ^ s2x[i]) == base[i]) for i in range(len(ALL)))
print('affine-ish check (informational):', ok)
