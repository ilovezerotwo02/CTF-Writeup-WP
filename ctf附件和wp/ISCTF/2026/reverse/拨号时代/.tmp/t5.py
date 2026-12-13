import struct

import arm64

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
prog = arm64.parse(open('dsp.asm', encoding='utf-8').read())
m = arm64.Mem()
m.add(0x1000000, 0x20000)
m.wr(0x1000000, 0x484, fw[0:0x484])
m.wr(0x1010484, 0x1588, fw[0x484:0x484 + 0x1588])
cpu = arm64.CPU(m, prog, 0x1010484)
cpu.ret_sentinel = 0xdead0000
stk = 0x2000000
m.add(stk, 0x40000)
m.add(0x20004000, 0x1000)
state = 0x3000000
m.add(state, 0x1000)
buf = 0x3010000
m.add(buf, 0x2000)
out = 0x3030000
m.add(out, 0x1000)

WATCH = {}
def hook(addr):
    pass

orig = cpu.exec_one
seq = []
def patched(mn, ops, addr):
    seq.append(addr)
    if addr in WATCH:
        print('  @%08x mn=%s ops=%s' % (addr, mn, ops))
    return orig(mn, ops, addr)

sd = open('apk/assets/backup_session.bin', 'rb').read()
off = 12
recs = []
for i in range(3):
    cid = sd[off:off + 16]
    hint = sd[off + 16:off + 32]
    tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
    off += 40
    tr = sd[off:off + tl]
    off += tl
    se = sd[off:off + sl]
    off += sl
    recs.append((cid, hint, tr, se))

cid, hint, tr, se = recs[0]
m.wr(state, 16, hint)
m.wr(buf, 0x2000, b'\0' * 0x2000)
m.wr(buf, len(se), se)
for i in range(64):
    m.wr(out + i, 1, 0)

# watch the checksum path
WATCH[0x1010a24] = 1
WATCH[0x1010a28] = 1
WATCH[0x1010a58] = 1
WATCH[0x1010a5c] = 1
WATCH[0x1010a88] = 1
WATCH[0x1010a8c] = 1
WATCH[0x1010abc] = 1
WATCH[0x1010ac0] = 1

for k in WATCH:
    a = k
cpu.exec_one = patched
cpu.SP = stk + 0x38000
cpu.X = [0] * 32
cpu.X[0] = 0xb4
cpu.X[1] = state
cpu.X[2] = buf
cpu.X[3] = len(se)
cpu.X[4] = out
cpu.X[30] = 0xdead0000
cpu.pc = 0x1010484
prev = None
try:
    cpu.run(maxsteps=50000000)
except Exception as e:
    print('EXC', e)
print('ret', hex(cpu.X[0]))
print('rec bytes 128..140:', se[128:140].hex())
print('KS base sp+0x2040 words:', [hex(m.rd(cpu.SP + 0x2040 + i * 4, 4).hex() if False else int.from_bytes(m.rd(cpu.SP + 0x2040 + i * 4, 4), 'little')) for i in range(10)])
