"""0xb4 完整跑通：三条 record 全部成功，抓 x4 的 40 字节（M），解 ENV4。"""
import hashlib
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93
import aesgcm

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'


def prog():
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    return arm64.parse(p.stdout, 0x1010484, 0x1011a0c)


def entries():
    d = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', d, 8)[0]
    out, off = [], 12
    for _ in range(n):
        cap = d[off:off + 16]
        hint = d[off + 16:off + 32]
        tl, sl = struct.unpack_from('<2I', d, off + 32)
        tr = d[off + 40:off + 40 + tl]
        se = d[off + 40 + tl:off + 40 + tl + sl]
        out.append(dict(cap=cap, hint=hint, trace=tr, sess=se))
        off += 40 + tl + sl
    return out


def env4(se):
    i = se.find(b'ENV4')
    if i < 0:
        return None
    ln = struct.unpack_from('<H', se, i + 16)[0]
    return dict(off=i, nonce=se[i + 4:i + 16], ln=ln,
                tag=se[i + 18:i + 34], ct=se[i + 34:i + 34 + ln])


def run_b4(key16, sess, P):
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
    try:
        cpu.run(maxsteps=200_000_000)
    except Exception as e:
        return None, None, '%s: %s' % (type(e).__name__, str(e)[:60])
    b, buf = mem._find(0x30200000)
    return cpu.get('w0'), bytes(buf[0:0x28]), None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    P = prog()
    es = entries()
    fw_sha = hashlib.sha256(open(cal93.FW, 'rb').read()).digest()
    print('fw_sha =', fw_sha.hex())

    for ri, ent in enumerate(es):
        e4 = env4(ent['sess'])
        sess = ent['sess'][:e4['off']] if e4 else ent['sess'][:399]
        w0, x4, err = run_b4(ent['hint'], sess, P)
        print('\n=== rec%d  w0=%s err=%s' % (ri, hex(w0) if w0 is not None else None, err))
        print('  M(x4 40B) =', x4.hex() if x4 else None)
        if not e4 or not x4:
            continue
        tr = ent['trace']
        tr_sha = hashlib.sha256(tr).digest()
        tr_nonce = tr[32:64]
        sess_sha = hashlib.sha256(sess).digest()
        hdr18 = ent['sess'][:18]

        Ms = {'x4[:32]': x4[:32], 'x4[8:40]': x4[8:40],
              'x4[:16]*2': x4[:16] * 2,
              'first16+last16': x4[:16] + x4[24:40]}
        ks = [b'DIAL4-ENVELOPE\x00', b'DIAL4-ENVELOPE',
              b'DIAL4-ENVELOPE\x00\x00']
        aads = {'sha_se+tr+h18': sess_sha + tr_sha + hdr18,
                'sha_se+tr+h18_low': (sess_sha + tr_sha + hdr18),
                'raw': sess + tr + hdr18}
        for mn_, mm in Ms.items():
            for kk in ks:
                for tn_nm, tn in (('trn', tr_nonce), ('sen', ent['sess'][16:48])):
                    K = hashlib.sha256(kk + mm + tn + fw_sha + tr_sha).digest()
                    for an, ad in aads.items():
                        try:
                            pt = aesgcm.gcm_decrypt(K, e4['nonce'], ad,
                                                    e4['ct'] + e4['tag'])
                        except Exception:
                            continue
                        if pt:
                            print('  *** HIT M=%s k=%r n=%s aad=%s' % (mn_, kk, tn_nm, an))
                            print('      pt =', pt)


if __name__ == '__main__':
    main()
