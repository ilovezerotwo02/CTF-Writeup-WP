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
m.add(stk, 0x20000)
state = 0x3000000
m.add(state, 0x1000)
stim = 0x3010000
m.add(stim, 0x1000)
out = 0x3020000
m.add(out, 0x1000)


def call(a0, a1, a2, a3, a4, steps=4000000):
    cpu.SP = stk + 0x10000
    cpu.X = [0] * 32
    cpu.X[0] = a0
    cpu.X[1] = a1
    cpu.X[2] = a2
    cpu.X[3] = a3
    cpu.X[4] = a4
    cpu.X[30] = 0xdead0000
    cpu.pc = 0x1010484
    cpu.run(maxsteps=steps)
    return cpu.X[0]


# op 0x93: x1=state(16B), x2=stim(8B), w3=len=8, x4=out
for i in range(16):
    m.wr(state + i, 1, 0)
m.wr(stim, 8, bytes.fromhex('d199c4ac21f0c7d0'))  # placeholder stim0=0xacc499d1 stim1=0x7f050851? test
m.wr(stim, 4, 0xacc499d1)
m.wr(stim + 4, 4, 0x7f050851)
r = call(0x93, state, stim, 8, out)
print('ret', hex(r))
print('out', bytes(m.rd(out + i, 1) for i in range(16)).hex())
print('state', bytes(m.rd(state + i, 1) for i in range(16)).hex())

# op 0xc7 stateless: x2=?, w3=?
for args in [(0xc7, 0, state, 0x1010, 0, 8, out)]:
    pass
m.wr(state, 4, 0xacc499d1)
m.wr(state + 4, 4, 0x7f050851)
r = call(0xc7, 0, state, 8, out)
print('c7 ret', hex(r))
print('c7 out', bytes(m.rd(out + i, 1) for i in range(16)).hex())
