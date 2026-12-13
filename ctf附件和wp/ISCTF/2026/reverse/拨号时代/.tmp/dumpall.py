"""dump rec0 完整解码文本 + 0xb4 输出，并做带 00 分隔符的 K/AAD 大扫。"""
import hashlib
import struct
import subprocess
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import arm64
import cal93
import aesgcm

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
sha = lambda b: hashlib.sha256(b).digest()


def prog():
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    return arm64.parse(p.stdout, 0x1010484, 0x1011a0c)


def run(key16, sess, P):
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    mem.add(0x30000000, 0x100)[0:16] = key16
    mem.add(0x30100000, 0x2000)[0:len(sess)] = sess
    mem.add(0x30200000, 0x400)
    cpu = arm64.CPU(mem, P, 0x1010484)
    cpu.SP = 0x70070000
    for r, v in (('x0', 0xB4), ('x1', 0x30000000), ('x2', 0x30100000),
                 ('x3', len(sess)), ('x4', 0x30200000)):
        cpu.set(r, v)
    cpu.ret_sentinel = 0xDEAD0000
    txt = {}
    orig = cpu.exec_one

    def patched(mn, ops, addr):
        if addr == 0x1011198:
            b, buf = mem._find(cpu.SP)
            o = cpu.SP - b
            txt.setdefault('t', bytes(buf[o + 0x38:o + 0x40]))
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    try:
        cpu.run(maxsteps=200_000_000)
    except Exception as e:
        return None, None, str(e)[:60]
    b, buf = mem._find(0x30200000)
    b2, bu2 = mem._find(cpu.SP)
    o2 = cpu.SP - b2
    text = bytes(bu2[o2 + 0x40:o2 + 0x40 + 0xA0])
    return cpu.get('w0'), bytes(buf[0:0x28]), text


def main():
    P = prog()
    d = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', d, 8)[0]
    es, off = [], 12
    for _ in range(n):
        tl, sl = struct.unpack_from('<2I', d, off + 32)
        es.append((d[off:off + 16], d[off + 16:off + 32],
                   d[off + 40:off + 40 + tl],
                   d[off + 40 + tl:off + 40 + tl + sl]))
        off += 40 + tl + sl

    fw_sha = sha(open(cal93.FW, 'rb').read())
    M0 = None
    for ri, (cap, hint, tr, se) in enumerate(es):
        i = se.find(b'ENV4')
        sess = se[:i] if i > 0 else se[:399]
        w0, x4, text = run(hint, sess, P)
        print('rec%d w0=%s' % (ri, hex(w0) if w0 is not None else None))
        if isinstance(text, bytes):
            print('   text =', text.split(b'\x00')[0])
        if x4 and w0 == 0x28 and M0 is None:
            M0 = x4[:32]
            print('   x4 =', x4.hex())

    if not M0:
        print('no M')
        return

    cap, hint, tr, se = es[0]
    i = se.find(b'ENV4')
    tail = se[i:]
    nonce = tail[4:16]
    ln = struct.unpack_from('<H', tail, 16)[0]
    tag = tail[18:34]
    ct = tail[34:34 + ln]
    sess = se[:i]
    tr_sha = sha(tr)
    sess_sha = sha(sess)

    Ms = {'M0': M0, 'M0hex': M0.hex().encode(), 'M0rev': M0[::-1]}
    fws = {'dsp': fw_sha, 'dsphex': fw_sha.hex().encode()}
    nonces = {'trn': tr[32:64], 'sen': se[16:48]}
    seps = [b'\x00', b'']

    aads = {
        'A1': sess_sha + tr_sha + tail[:18],
        'A2': sha(sess + tr + tail[:18]),
        'A3': sess_sha + tr_sha + se[:18],
        'A4': sess_sha + tr_sha,
        'A4b': sess_sha + tr_sha + b'\x00',
        'A5': sess_sha + b'\x00' + tr_sha + b'\x00' + tail[:18],
    }
    hits = 0
    for mn_, M in Ms.items():
        for fn, fs in fws.items():
            for nn, tn in nonces.items():
                for s1 in seps:
                    for s2 in seps:
                        K = sha(b'DIAL4-ENVELOPE' + s1 + M + s2 + tn + fs + tr_sha)
                        for an, ad in aads.items():
                            try:
                                pt = aesgcm.gcm_decrypt(K, nonce, ad, ct + tag)
                            except Exception:
                                continue
                            if pt:
                                print('*** HIT M=%s fw=%s n=%s aad=%s s=%r,%r' %
                                      (mn_, fn, nn, an, s1, s2))
                                print('    pt =', pt)
                                hits += 1
    print('hits =', hits)


if __name__ == '__main__':
    main()
