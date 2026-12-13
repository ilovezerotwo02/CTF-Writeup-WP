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
m.add(stk, 0x80000)
m.add(0x20004000, 0x1000)
state = 0x3000000
m.add(state, 0x1000)
buf = 0x3010000
m.add(buf, 0x2000)
out = 0x3030000
m.add(out, 0x1000)


class Stop(Exception):
    pass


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

found = []


def run_one(se, pe, x1buf, label):
    m.wr(state, 16, x1buf)
    m.wr(buf, 0x2000, b'\0' * 0x2000)
    m.wr(buf, len(se), se)
    cpu.SP = stk + 0x70000
    cpu.X = [0] * 32
    cpu.X[0] = 0xb4
    cpu.X[1] = state
    cpu.X[2] = buf
    cpu.X[3] = pe
    cpu.X[4] = out
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cap = {}

    def patched(mn, ops, addr):
        if addr == 0x1010ac0:
            cap['w18'] = cpu.get('w18')
            cap['w15'] = cpu.get('w15')
            raise Stop
        return orig(mn, ops, addr)

    global orig
    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=80000000)
    except Stop:
        pass
    except Exception as e:
        return label, 'EXC %r' % e
    cpu.exec_one = orig
    if 'w18' not in cap:
        return label, 'no-check (ret %#x)' % cpu.X[0]
    return label, 'w18=%#010x %s' % (cap['w18'], 'PASS' if cap['w18'] <= 5 else 'fail')


orig = cpu.exec_one

for si, (cid, hint, tr, se) in enumerate(recs):
    pe = struct.unpack('<I', se[96:100])[0]
    cands = [
        ('hint%d' % si, hint),
        ('cid%d' % si, cid),
        ('sha%d' % si, se[48:64]),
        ('nonce%d' % si, se[16:32]),
        ('zero', b'\0' * 16),
    ]
    for name, v in cands:
        lab, res = run_one(se, pe, v, 'sess%d/%s' % (si, name))
        print('%-22s %s' % (lab, res))
    print()
