"""鏋氫妇 6 鏉¤褰曟墍鏈夊悎娉曞垎鍓诧紝瀵规瘡涓垎鍓茶В GF(2) 鏂圭▼缁勶紝鎵惧嚭涓€鑷寸殑閭ｄ釜銆?
璁板綍闀垮害: V = ror(ctx[seal&7] ^ ctx[(seal+3)&7], shift(seal)) ^ u ^ 0x6D2B79F5
ctx[i] = (x[i%4] << SH[i]) ^ S[i] ^ K[i]     (i=0..7)
"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SD = open(os.path.join(HERE, 'apk', 'assets', 'backup_session.bin'), 'rb').read()

SH = [4, 9, 14, 19, 24, 29, 3, 8]
K = [0x38eb6a67, 0x6eb3cb00, 0x1917587f, 0xf0b7d3ee,
     0x78dcd387, 0xb75ceedd, 0xbd49962e, 0xaa010f0a]
M = 0xFFFFFFFF
C = 0x6D2B79F5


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


def shift_of(seal):
    w10 = (seal * 0x843) >> 16
    w15 = (seal - w10) & 0xFFFE
    w10 = w10 + (w15 >> 1)
    w10 = seal + (w10 >> 4)
    return (~w10) & 31


def rol32(v, n):
    n &= 31
    return (((v << n) | (v >> (32 - n))) & M) if n else (v & M)


def ror32(v, n):
    n &= 31
    return (((v >> n) | (v << (32 - n))) & M) if n else (v & M)


def all_splits(sess):
    endoff = struct.unpack_from('<I', sess, 96)[0]
    body = sess[0x80:endoff]
    n = 6
    out = []

    def dfs(idx, pos, acc):
        if idx == n:
            if pos == len(body):
                out.append(list(acc))
            return
        if pos + 8 > len(body):
            return
        if body[pos] > 1:
            return
        remain = len(body) - pos
        left = n - idx - 1
        for V in range(6, min(0x1001, remain + 1)):
            if remain - V < left * 6 or remain - V > left * 0x1000:
                continue
            if idx + 1 < n:
                npos = pos + V
                if npos + 8 <= len(body) and body[npos] > 1:
                    continue
            flag = body[pos + 1]
            seal = struct.unpack_from('<H', body, pos + 2)[0]
            u = struct.unpack_from('<I', body, pos + 4)[0]
            acc.append((idx, pos, body[pos], flag, seal, u, V))
            dfs(idx + 1, pos + V, acc)
            acc.pop()

    dfs(0, 0, [])
    return out, body


def solve_gf2(rows, ncols):
    m = list(rows)
    piv, r = [], 0
    for c in range(ncols):
        p = None
        for i in range(r, len(m)):
            if (m[i] >> c) & 1:
                p = i
                break
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        for i in range(len(m)):
            if i != r and ((m[i] >> c) & 1):
                m[i] ^= m[r]
        piv.append(c)
        r += 1
    for i in range(r, len(m)):
        if (m[i] & ((1 << ncols) - 1)) == 0 and ((m[i] >> ncols) & 1):
            return None
    sol = 0
    for i, c in enumerate(piv):
        if (m[i] >> ncols) & 1:
            sol |= 1 << c
    return sol


def build_rows(sess, split):
    S = [struct.unpack_from('<I', sess, 0x10 + 4 * i)[0] for i in range(8)]
    rows = []
    for (_, _, typ, flag, seal, u, V) in split:
        a = seal & 7
        b = (seal + 3) & 7
        sh = shift_of(seal)
        rhs = rol32((V ^ u ^ C) & M, sh) ^ S[a] ^ S[b] ^ K[a] ^ K[b]
        for bit in range(32):
            row = 0
            # rol(x,R) 鐨勭 bit 浣?= x 鐨勭 ((bit - R) mod 32) 浣?            row |= 1 << ((a % 4) * 32 + ((bit - SH[a]) % 32))
            row |= 1 << ((b % 4) * 32 + ((bit - SH[b]) % 32))
            row |= ((rhs >> bit) & 1) << 128
            rows.append(row)
    return rows


def verify(sess, split, x):
    S = [struct.unpack_from('<I', sess, 0x10 + 4 * i)[0] for i in range(8)]
    ctx = [((x[i % 4] << SH[i]) & M) ^ S[i] ^ K[i] for i in range(8)]
    ok = 0
    for (_, _, typ, flag, seal, u, V) in split:
        a = seal & 7
        b = (seal + 3) & 7
        pred = (ror32(ctx[a] ^ ctx[b], shift_of(seal)) ^ u ^ C) & M
        ok += (pred == V)
    return ok, ctx


def main():
    es = entries()
    for ei, (cap, hint, tr, se) in enumerate(es):
        sp, body = all_splits(se)
        print('=== entry%d splits=%d' % (ei, len(sp)))
        good = 0
        for k, s in enumerate(sp):
            rows = build_rows(se, s)
            sol = solve_gf2(rows, 128)
            if sol is None:
                continue
            x = [(sol >> (32 * i)) & M for i in range(4)]
            ok, ctx = verify(se, s, x)
            good += 1
            print('  split#%d x=%s verify=%d/6' % (k, ['%08x' % v for v in x], ok))
            print('    V=%s seal=%s' % ([r[6] for r in s], ['%04x' % r[4] for r in s]))
            print('    hint=%s' % hint.hex())
            # 浜ゅ弶楠岃瘉鍏跺畠 entry
            for ej, (c2, h2, t2, s2) in enumerate(es):
                if ej == ei:
                    continue
                sp2, _ = all_splits(s2)
                for s2k in sp2:
                    ok2, _ = verify(s2, s2k, x)
                    if ok2 == 6:
                        print('    !! cross-ok entry%d split#%d' % (ej, sp2.index(s2k)))
        print('  consistent splits: %d' % good)


if __name__ == '__main__':
    main()

