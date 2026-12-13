"""在 0x101117c 强制跳成功路径，抓 x4 输出 0x40 字节；ENV4 尾部按 magic|nonce[12]|u16len|tag[16]|ct 解。"""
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


def entries_raw():
    d = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', d, 8)[0]
    out, off = [], 12
    for i in range(n):
        cap = d[off:off + 16]
        hint = d[off + 16:off + 32]
        tl, sl = struct.unpack_from('<2I', d, off + 32)
        tr = d[off + 40:off + 40 + tl]
        se = d[off + 40 + tl:off + 40 + tl + sl]
        out.append(dict(cap=cap, hint=hint, trace=tr, sess=se))
        off += 40 + tl + sl
    return out


def env4(se):
    d = open(cal93.SD, 'rb').read()
    # 找 ENV4 在 sess 内
    i = se.find(b'ENV4')
    if i < 0:
        return None
    nonce = se[i + 4:i + 16]
    ln = struct.unpack_from('<H', se, i + 16)[0]
    tag = se[i + 18:i + 34]
    ct = se[i + 34:i + 34 + ln]
    return dict(off=i, nonce=nonce, ln=ln, tag=tag, ct=ct)


def run_b4(key16, sess, P):
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)
    mem.add(0x30000000, 0x100)[0:16] = key16
    mem.add(0x30100000, 0x2000)[0:len(sess)] = sess
    mem.add(0x30200000, 0x400)

    cpu = arm64.CPU(mem, P, 0x1010484)
    SP0 = 0x70070000
    cpu.SP = SP0
    for r, v in (('x0', 0xB4), ('x1', 0x30000000), ('x2', 0x30100000),
                 ('x3', len(sess)), ('x4', 0x30200000)):
        cpu.set(r, v)
    cpu.ret_sentinel = 0xDEAD0000

    orig = cpu.exec_one
    txt = [b'']
    seq = [None]
    op = [None]

    def patched(mn, ops, addr):
        if addr == 0x101117c:          # 强制走成功分支
            return 0x1011198
        if addr == 0x1011198:
            FR = SP0 - 0x40f0
            b, buf = mem._find(FR)
            o = FR - b
            txt[0] = bytes(buf[o + 0x40:o + 0x70])
            seq[0] = struct.unpack_from('<I', buf, o + 0x2c)[0]
            op[0] = struct.unpack_from('<I', buf, o + 0x28)[0]
        return orig(mn, ops, addr)

    cpu.exec_one = patched
    err = None
    try:
        cpu.run(maxsteps=60_000_000)
    except Exception as e:
        err = '%s: %s' % (type(e).__name__, e)

    b2, bu2 = mem._find(0x30200000)
    x4b = bytes(bu2[0:0x40])
    return cpu.get('w0'), x4b, txt[0], seq[0], op[0], err


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    P = prog()
    es = entries_raw()
    fw_sha = hashlib.sha256(open(cal93.FW, 'rb').read()).digest()

    for ri, ent in enumerate(es):
        e4 = env4(ent['sess'])
        endoff = e4['off'] if e4 else 399
        sess = ent['sess'][:endoff]
        w0, x4b, txt, seq, op, err = run_b4(ent['hint'], sess, P)
        print('rec%d w0=%s err=%s' % (ri, hex(w0) if w0 is not None else None, err))
        print('  text =', txt)
        print('  op=%s seq=%s' % (op, seq))
        print('  x4   =', x4b.hex())
        if not e4:
            continue
        print('  ENV4 nonce=%s len=%d tag=%s' % (e4['nonce'].hex(), e4['ln'], e4['tag'].hex()))

        tr = ent['trace']
        tr_sha = hashlib.sha256(tr).digest()
        tr_nonce = tr[32:64]
        sess_sha = hashlib.sha256(sess).digest()
        hdr18 = ent['sess'][:18]

        cands = {
            'x4[0:32]': x4b[0:32], 'x4[8:40]': x4b[8:40],
            'x4[0:16]*2': x4b[0:16] * 2, 'x4[16:48]': x4b[16:48],
            'txt+pad': (txt + b'\x00' * 32)[:32],
            'hint': ent['hint'], 'hint2': ent['hint'] * 2,
        }
        ks = {'w00': b'DIAL4-ENVELOPE\x00', 'no00': b'DIAL4-ENVELOPE'}
        aads = {
            'sha_se+tr+hdr': sess_sha + tr_sha + hdr18,
            'raw': sess + tr + hdr18,
            'sha_all': hashlib.sha256(sess + tr + hdr18).digest(),
            'sha_se_only': sess_sha + tr_sha,
        }
        hits = 0
        for cn, mm in cands.items():
            for kn, kk in ks.items():
                for tn_nm, tn in (('trn', tr_nonce), ('sen', ent['sess'][16:48])):
                    K = hashlib.sha256(kk + mm + tn + fw_sha + tr_sha).digest()
                    for an, ad in aads.items():
                        try:
                            pt = aesgcm.gcm_decrypt(K, e4['nonce'], ad, e4['ct'] + e4['tag'])
                        except Exception:
                            continue
                        if pt:
                            print('  *** HIT m=%s k=%s n=%s aad=%s' % (cn, kn, tn_nm, an))
                            print('      pt=%r' % pt[:300])
                            hits += 1
        print('  hits=%d' % hits)


if __name__ == '__main__':
    main()
