"""用记录长度方程解出 x1（16 字节真实启动态）。

ctx[i] = (x[i%4] << SH[i]) ^ S[i] ^ K[i]
   i=0..3: SH=[4,9,14,19],  K=rodata[0x250]
   i=4..7: SH=[24,29,3,8],  K=rodata[0x200]
S[i] = u32 LE @ session[0x10+4i]

记录长度: V = ror(ctx[seal&7] ^ ctx[(seal+3)&7], S_shift(seal)) ^ u ^ 0x6D2B79F7
=> (x[a]<<SH[a]) ^ (x[b]<<SH[b]) = rol(V ^ u ^ 0x6D2B79F7, S_shift) ^ S[a] ^ S[b] ^ K[a] ^ K[b]
纯 GF(2) 线性方程组，高斯消元求解。
"""
import itertools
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


def shift_of(seal):
    w10 = (seal * 0x843) >> 16
    w15 = (seal - w10) & 0xFFFE
    w10 = w10 + (w15 >> 1)
    w10 = seal + (w10 >> 4)
    return (~w10) & 31


def rol32(v, n):
    n &= 31
    return ((v << n) | (v >> (32 - n))) & M if n else v & M


def split(sess):
    """返回 6 条记录 (typ, flag, seal, u, V, data)。"""
    endoff = struct.unpack_from('<I', sess, 96)[0]
    body = sess[0x80:endoff]
    n = 6
    res = []

    def dfs(idx, pos, acc):
        if res:
            return
        if idx == n:
            if pos == len(body):
                res.extend(acc)
            return
        if pos + 8 > len(body):
            return
        typ = body[pos]
        if typ > 1:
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
            acc.append((typ, flag, seal, u, V, body[pos + 8:pos + V]))
            dfs(idx + 1, pos + V, acc)
            acc.pop()
            if res:
                return

    dfs(0, 0, [])
    return res


# ---------- GF(2) 线性求解 ----------
def solve_gf2(rows, nvars):
    """rows: list of (dict var->coef_bitmask? ) 简化：rows = [(coeff_int_over_nvars, rhs_bit)]
    但变量是 32 位字，故每个方程是 32 个 GF(2) 约束。用 bit 矩阵：nrows x (nvars+1)。"""
    # 每个未知量 bit: x[w]*32 + b
    m = list(rows)
    ncols = nvars
    piv = []
    r = 0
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
    # 检查一致性：是否有 0 == 1
    for i in range(r, len(m)):
        if (m[i] & ((1 << ncols) - 1)) == 0 and ((m[i] >> ncols) & 1):
            return None
    sol = 0
    for i, c in enumerate(piv):
        if (m[i] >> ncols) & 1:
            sol |= 1 << c
    return sol


def eq_rows(sess):
    """把 6 条记录的方程转成 GF(2) 行（128 变量 + 1 rhs）。"""
    recs = split(sess)
    if len(recs) != 6:
        return None, None
    S = [struct.unpack_from('<I', sess, 0x10 + 4 * i)[0] for i in range(8)]
    rows = []
    for (typ, flag, seal, u, V, data) in recs:
        a = seal & 7
        b = (seal + 3) & 7
        sh = shift_of(seal)
        rhs = rol32(V ^ u ^ C, sh) ^ S[a] ^ S[b] ^ K[a] ^ K[b]
        # 方程: (x[a%4]<<SH[a]) ^ (x[b%4]<<SH[b]) = rhs
        for bit in range(32):
            row = 0
            ra = rhs >> bit & 1
            # (x[a%4]<<SH[a]) 的第 bit 位 = x[a%4] 的第 (bit-SH[a]) 位
            if bit - SH[a] >= 0:
                row |= 1 << ((a % 4) * 32 + (bit - SH[a]))
            if bit - SH[b] >= 0:
                row |= 1 << ((b % 4) * 32 + (bit - SH[b]))
            row |= ra << 128
            rows.append(row)
    return rows, recs


def ctx_from_x(x, sess):
    S = [struct.unpack_from('<I', sess, 0x10 + 4 * i)[0] for i in range(8)]
    return [((x[i % 4] << SH[i]) & M) ^ S[i] ^ K[i] for i in range(8)]


def check(x, sess):
    recs = split(sess)
    ctx = ctx_from_x(x, sess)
    ok = 0
    for (typ, flag, seal, u, V, data) in recs:
        a = seal & 7
        b = (seal + 3) & 7
        sh = shift_of(seal)
        r = ror32(ctx[a] ^ ctx[b], sh)
        pred = (r ^ u ^ C) & M
        ok += (pred == V)
    return ok, recs


def ror32(v, n):
    n &= 31
    return ((v >> n) | (v << (32 - n))) & M if n else v & M


def main():
    es = entries()
    # 先用 entry0 单独解
    for ei, (cap, hint, tr, se) in enumerate(es):
        rows, recs = eq_rows(se)
        print('entry%d eqs=%d vars=128' % (ei, len(rows) if rows else -1))
        if not rows:
            print('  split failed'); continue
        sol = solve_gf2(rows, 128)
        if sol is None:
            print('  INCONSISTENT'); continue
        x = [(sol >> (32 * i)) & M for i in range(4)]
        print('  x = %s' % ['%08x' % v for v in x])
        ok, rr = check(x, se)
        print('  self-check V: %d/6' % ok)
        # 用其它 entry 交叉验证（同一 x）
        for ej, (c2, h2, t2, s2) in enumerate(es):
            if ej == ei:
                continue
            ok2, _ = check(x, s2)
            print('    vs entry%d: %d/6' % (ej, ok2))


if __name__ == '__main__':
    main()
