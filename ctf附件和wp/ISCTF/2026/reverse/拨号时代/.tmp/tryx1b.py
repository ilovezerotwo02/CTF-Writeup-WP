"""解析 D5HOLD、跑 0x93 链得到若干状态候选，再逐个喂 0xb4，看谁能解出以 b'CHT5' 开头的输出。"""
import itertools
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93
import chain_all
from model93 import samp93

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


def run_b4(key16, sess, want_out=False, maxsteps=20_000_000):
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    mem.add(0x30000000, 0x100)[0:16] = key16
    mem.add(0x30100000, 0x2000)[0:len(sess)] = sess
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
        return None, 'EXC:' + str(e)[:30]
    w0 = cpu.get('w0')
    if not want_out:
        return w0, None
    sp = 0x70070000 - 0x40f0
    base, buf = mem._find(sp)
    o = sp - base
    return w0, bytes(buf[o + 0x40:o + 0x90])


def parse_hold():
    data = open(os.path.join(HERE, 'apk', 'assets', 'diagnostic_trace.bin'), 'rb').read()
    magic = data[:8]
    cnt, start = struct.unpack_from('<2I', data, 8)
    items = []
    for i in range(cnt):
        rnd, stim, port, cap, w = struct.unpack_from('<IIIHH', data, 16 + 16 * i)
        items.append(dict(rnd=rnd, stim=stim, port=port, cap=cap, w=w))
    return magic, cnt, start, items


def chain_states():
    """返回 {name: [(4 words)]} 候选状态序列，含 20 轮末态与继续 4 轮的末态等。"""
    out = {}
    data = open(cal93.SD, 'rb').read()
    for rec in range(3):
        tr, se = cal93.load_rec(rec)
        t = chain_all.parse_trace(tr)
        # entry 内 hint：rec 起始偏移 + 16
        off = 12 + rec * 0x66F
        hint = data[off + 16:off + 32]
        t['hint'] = hint
        seq = chain_all.build_seq(t, 'round')
        st = list(struct.unpack('<4I', hint))
        states20 = []
        for kind, rnd, word, port, cap, idx in seq:
            a = rnd
            _, st = samp93(a, word, st)
            states20.append(list(st))
        out['rec%d_hint' % rec] = list(struct.unpack('<4I', hint))
        out['rec%d_after20' % rec] = list(st)
        out['rec%d_mid10' % rec] = states20[9]
        # 继续 D5HOLD 的 4 轮
        magic, cnt, startr, items = parse_hold()
        st2 = list(st)
        for it in items:
            _, st2 = samp93(it['rnd'], it['stim'], st2)
        out['rec%d_after24' % rec] = list(st2)
    return out


def variants(words):
    """由 4 个 u32 造出多种 16 字节排布。"""
    b_le = struct.pack('<4I', *words)
    b_be = struct.pack('>4I', *words)
    v = {
        'le': b_le,
        'be': b_be,
        'le_rev': b_le[::-1],
        'le_wordswap': struct.pack('<4I', *words[::-1]),
        'le_rot1': struct.pack('<4I', *(words[1:] + words[:1])),
    }
    # 每字内字节反转
    v['le_bswap'] = b''.join(struct.pack('<I', int.from_bytes(struct.pack('>I', w), 'little')) for w in words)
    return v


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    magic, cnt, startr, items = parse_hold()
    print('hold magic=%r cnt=%d start=%d' % (magic, cnt, startr))
    for it in items:
        print('  ', it)

    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]

    states = chain_states()
    print('\nstates:')
    for k, v in states.items():
        print('  %-16s %s' % (k, ' '.join('%08x' % x for x in v)))

    t0 = time.time()
    hits = []
    n = 0
    for name, ws in states.items():
        for vn, b in variants(ws).items():
            n += 1
            w0, out = run_b4(b, sess, want_out=True)
            ok = out is not None and out[:4] == b'CHT5'
            if ok or (w0 == 0x28):
                hits.append((name, vn, b.hex(), w0, out))
                print('*** %s/%s %s w0=%s out=%r' % (name, vn, b.hex(), hex(w0 or 0), out[:48] if out else None))
    print('tried %d in %.1fs, hits=%d' % (n, time.time() - t0, len(hits)))


if __name__ == '__main__':
    main()
