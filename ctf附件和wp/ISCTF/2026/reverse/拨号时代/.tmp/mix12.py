"""实现 0xb4 的 ctx 初始化 + 12 轮 mix，用 V 方程检验 x1 候选（hint 等）。

ctx[0..3] = (x1 << [4,9,14,19])  ^ session[0x10:0x20] ^ rodata[0x250]
ctx[4..7] = (x1 << [24,29,3,8])  ^ session[0x20:0x30] ^ rodata[0x200]
然后 12 轮 mix（0x10106b0 循环）。
记录长度 V = ror(ctx[seal&7] ^ ctx[(seal+3)&7], shift(seal)) ^ u ^ 0x6D2B79F7，须在 [6,0x1000]。
"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
M32 = 0xFFFFFFFF

FW = open(os.path.join(HERE, 'apk', 'assets', 'dsp_handler.bin'), 'rb').read()
SD = open(os.path.join(HERE, 'apk', 'assets', 'backup_session.bin'), 'rb').read()

SBOX = FW[0x2c8:0x2c8 + 256]
K_LO = list(struct.unpack('<4I', FW[0x250:0x260]))
K_HI = list(struct.unpack('<4I', FW[0x200:0x210]))
SH_LO = [4, 9, 14, 19]
SH_HI = [24, 29, 3, 8]
C = 0x6D2B79F7


def entries():
    n = struct.unpack_from('<I', SD, 8)[0]
    p, out = 12, []
    for _ in range(n):
        cap = SD[p:p + 16]; hint = SD[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', SD, p + 32)
        p += 40
        tr = SD[p:p + tl]; p += tl
        se = SD[p:p + sl]; p += sl
        out.append((cap, hint, tr, se))
    return out


def ror32(v, n):
    n &= 31
    return (((v >> n) | (v << (32 - n))) & M32) if n else (v & M32)


def shift_of(seal):
    w10 = (seal * 0x843) >> 16
    w15 = (seal - w10) & 0xFFFE
    w10 = w10 + (w15 >> 1)
    w10 = seal + (w10 >> 4)
    return (~w10) & 31


def init_ctx(x, sess):
    S = [struct.unpack_from('<I', sess, 0x10 + 4 * i)[0] for i in range(8)]
    ctx = [0] * 8
    for i in range(4):
        ctx[i] = (((x[i] << SH_LO[i]) & M32) ^ S[i] ^ K_LO[i]) & M32
        ctx[4 + i] = (((x[i] << SH_HI[i]) & M32) ^ S[4 + i] ^ K_HI[i]) & M32
    return ctx


def round_mix(ctx, rnd):
    w11 = 0x9E3779B9
    w13 = rnd
    w15 = -5
    x16 = 0
    while True:
        x17 = x16 + 1
        w18i = (x16 + 5) & 7
        w0 = ctx[x16]
        i1 = x17 & 7
        w1 = ctx[i1]
        v18 = ctx[w18i]
        w7 = (w13 ^ x16) & M32
        w5 = (w0 ^ w13 ^ v18) & M32
        w6 = (i1 >> 16) & 0xFF
        w7 = (w11 + w7) & M32
        w0 = (w0 + w7) & M32
        b5 = SBOX[w5 & 0xFF]
        b6 = SBOX[w6]
        w5v = (b5 | (b6 << 16)) & M32
        w6b = (v18 >> 27) & 0xF
        w0 = (w0 + w5v) & M32
        w1s = (w15 - w6b) & M32
        w0 = ror32(w0, w1s)
        ctx[x16] = (w0 ^ v18) & M32
        x16 = x17
        if x16 == 8:
            break
    # 旋转 ctx[0], ctx[3], ctx[6]
    a, b, c = ctx[0], ctx[3], ctx[6]
    ctx[0] = b
    ctx[3] = c
    ctx[6] = a


def mix12(ctx):
    for r in range(12):
        round_mix(ctx, r)
    return ctx


def vs(x, sess):
    """返回 6 条记录的 V 列表（不检查合法性）。"""
    endoff = struct.unpack_from('<I', sess, 96)[0]
    body = sess[0x80:endoff]
    ctx = mix12(init_ctx(x, sess))
    out = []
    pos = 0
    for _ in range(6):
        if pos + 8 > len(body):
            break
        typ = body[pos]
        if typ > 1:
            out.append(('BADTYPE', typ)); break
        seal = struct.unpack_from('<H', body, pos + 2)[0]
        u = struct.unpack_from('<I', body, pos + 4)[0]
        a, b = seal & 7, (seal + 3) & 7
        V = (ror32(ctx[a] ^ ctx[b], shift_of(seal)) ^ u ^ C) & M32
        out.append(V)
        pos += V
    return out, pos, len(body)


def main():
    es = entries()
    for ei, (cap, hint, tr, se) in enumerate(es):
        print('=== entry%d' % ei)
        cands = {
            'hint': list(struct.unpack('<4I', hint)),
            'hint_rev': list(struct.unpack('<4I', hint[::-1])),
            'cap': list(struct.unpack('<4I', cap)),
            'zero': [0, 0, 0, 0],
            'trace_nonce0': list(struct.unpack('<4I', tr[32:48])),
            'sess_nonce0': list(struct.unpack('<4I', se[16:32])),
        }
        for nm, x in cands.items():
            v, pos, tot = vs(x, se)
            ok = (pos == tot and all(isinstance(t, int) and 6 <= t <= 0x1000 for t in v))
            print('  %-14s V=%s endpos=%d/%d %s' % (
                nm, [t if isinstance(t, int) else t for t in v], pos, tot, 'OK' if ok else ''))


if __name__ == '__main__':
    main()
