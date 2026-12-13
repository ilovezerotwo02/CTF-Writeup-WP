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

sd = open('apk/assets/backup_session.bin', 'rb').read()
off = 12
hint = sd[off + 16:off + 32]
tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
off += 40
se = sd[off + tl:off + tl + sl]
pe = struct.unpack('<I', se[96:100])[0]

m.wr(state, 16, hint)
m.wr(buf, 0x2000, b'\0' * 0x2000)
m.wr(buf, len(se), se)

print('session rec bytes 128..176:')
for i in range(128, 176, 16):
    print('  [%3d] %s' % (i, se[i:i + 16].hex()))

order = []
orig = cpu.exec_one


def patched(mn, ops, addr):
    order.append(addr)
    if 0x1010a10 <= addr <= 0x1010ac8:
        sp = cpu.SP
        print('  %08x %-8s %-22s | w0=%08x w10=%08x w15=%08x w16=%08x w17=%08x w18=%08x w19=%08x x5=%08x'
              % (addr, mn, ' '.join(ops), cpu.get('w0'), cpu.get('w10'), cpu.get('w15'),
                 cpu.get('w16'), cpu.get('w17'), cpu.get('w18'), cpu.get('w19'), cpu.get('x5')))
    return orig(mn, ops, addr)


cpu.exec_one = patched
cpu.SP = stk + 0x70000
cpu.X = [0] * 32
cpu.X[0] = 0xb4
cpu.X[1] = state
cpu.X[2] = buf
cpu.X[3] = pe
cpu.X[4] = out
cpu.X[30] = 0xdead0000
cpu.pc = 0x1010484
try:
    cpu.run(maxsteps=80000000)
except Exception as e:
    print('EXC', repr(e))
print('ret', hex(cpu.X[0]))

# dump the 0x2040 area the slot lives in
print('sp+0x2040 32 bytes:', bytes(m.rd(cpu.SP + 0x2040 + i, 1) for i in range(32)).hex())
print('slot0 [0x20]=', int.from_bytes(m.rd(cpu.SP + 0x2040 + 0x20, 4), 'little'),
      '[0x2c]=', int.from_bytes(m.rd(cpu.SP + 0x2040 + 0x2c, 4), 'little'))
