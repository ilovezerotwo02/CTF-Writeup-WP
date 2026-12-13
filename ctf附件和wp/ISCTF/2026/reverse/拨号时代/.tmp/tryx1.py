"""用多种 x1 候选跑 0xb4，找出能通过 CHT5 校验的那一个。

关键约束（0x10111a8 起）：
  [sp+0x40] 必须 == 0x35585443 ("CHT5")
  [sp+0x4b] == 0x0a, [sp+0x44]==':' , [sp+0x47]==':'
  [sp+0x45] in 'A'..'F', [sp+0x46],[sp+0x48],[sp+0x49],[sp+0x4a] in '0'..'9'
  w10 = eor-fold(sp+0x40..+0x40+w20) 必须 == [sp+0x30]
"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93
import chain_all

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
_PROG = None


def prog():
    global _PROG
    if _PROG is None:
        p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                            '--start-address=0x1010484', '--stop-address=0x1011a0c',
                            cal93.FW], capture_output=True, text=True, errors='replace')
        _PROG = arm64.parse(p.stdout, 0x1010484, 0x1011a0c)
    return _PROG


def run(key16, sess, maxsteps=20_000_000):
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    kb = mem.add(0x30000000, 0x100)
    kb[0:16] = key16
    sb = mem.add(0x30100000, 0x2000)
    sb[0:len(sess)] = sess
    mem.add(0x30200000, 0x400)

    cpu = arm64.CPU(mem, prog(), 0x1010484)
    cpu.SP = 0x70070000
    cpu.set('x0', 0xB4)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30100000)
    cpu.set('x3', len(sess))
    cpu.set('x4', 0x30200000)
    cpu.ret_sentinel = 0xDEAD0000
    try:
        cpu.run(maxsteps=maxsteps)
    except Exception as e:
        return 'EXC:' + str(e)[:40], None, None
    sp = 0x70070000 - 0x40f0
    base, buf = mem._find(sp + 0x40)
    o = sp + 0x40 - base
    out = bytes(buf[o:o + 64])
    out40 = bytes(mem._find(0x30200000)[1][0:64])
    return cpu.get('w0'), out, out40


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ents = chain_all.entries()
    data = open(cal93.SD, 'rb').read()
    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]

    hint = data[0xC + 16:0xC + 32]
    nonce = tr[32:64]

    cands = {}
    cands['hint'] = hint
    cands['zero'] = bytes(16)
    cands['nonce[:16]'] = nonce[:16]
    cands['nonce[16:32]'] = nonce[16:32]
    cands['nonce[32:48]'] = nonce[32:48] if len(nonce) >= 48 else nonce[-16:]
    # 0x93 chain final state (3 records each)
    for i in range(3):
        t, s = cal93.load_rec(i)
        r = chain_all.run_chain(t, data[0xC + i * 0x66F + 16:0xC + i * 0x66F + 32]
                                if False else None, mode='obs', ab='round_port')
        if r:
            st = r['state']
            cands['chain%d_final(%s)' % (i, r.get('seed_name', '?'))] = struct.pack('<4I', *[x & 0xFFFFFFFF for x in st])

    print('=== candidates ===')
    for name, k in cands.items():
        w0, out, out40 = run(k, sess)
        tag = ''
        if out and out[:4] == b'CHT5':
            tag = '  <<<< CHT5!'
        print('%-32s x1=%s  w0=%s%s' % (name, k.hex(), w0 if isinstance(w0, str) else hex(w0), tag))
        if out:
            print('    out40=%r' % out[:48])
            print('    x4   =%s' % (out40 or b'').hex())


if __name__ == '__main__':
    main()
