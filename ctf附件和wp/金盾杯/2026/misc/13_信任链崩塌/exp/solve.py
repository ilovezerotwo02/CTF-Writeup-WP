#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
13 信任链崩塌 —— 完整一键复现（从 attachments 到 flag）

链条：
  1. 用 primary_public_key 确定性验证 64 条签名 -> 筛出 48 条真签名，确定 z = sha256(message)
  2. ECDSA HNP（nonce 高 12 位已知，由 tick 反推 u）-> 恢复私钥 d
  3. fault_capsule: KDF = SHA256("QF18/fault-channel/v1" || d32 || strap16)，暴力 strap
  4. RSA-CRT 故障：gcd(s_good^e - m, s_faulty^e - m, n) 分解 1024bit n
  5. boot_capsule: 已知素数低 288 位 -> Coppersmith 小根 -> 分解第二把 RSA
  6. 用解出的 archive key 解 sealed_payload -> flag

用法: python3 solve.py
"""
import json
import hashlib
import math
import os
import sys

from fpylll import IntegerMatrix, LLL
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = os.path.dirname(os.path.abspath(__file__))
ATT = os.path.join(HERE, '..', 'work', 'src', 'attachments')
ATT = os.path.abspath(ATT)

P  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
G = (GX, GY)
HALF = 1 << 243


# ---------------- secp256k1 ----------------
def inv(a, m):
    return pow(a, m - 2, m)


def ec_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    lam = ((3 * x1 * x1) * inv(2 * y1, P) % P) if p1 == p2 else ((y2 - y1) * inv(x2 - x1, P) % P)
    x3 = (lam * lam - x1 - x2) % P
    return (x3, (lam * (x1 - x3) - y1) % P)


def ec_mul(k, pt):
    r = None
    while k:
        if k & 1:
            r = ec_add(r, pt)
        pt = ec_add(pt, pt)
        k >>= 1
    return r


def ecdsa_verify(Q, z, r, s):
    if not (1 <= r < N and 1 <= s < N):
        return False
    w = inv(s, N)
    X = ec_add(ec_mul(z * w % N, G), ec_mul(r * w % N, Q))
    return X is not None and X[0] % N == r


# ---------------- 1. 确定性筛选真签名 ----------------
def select_real_signatures(rows, Q):
    """返回 (真签名 index 列表, 每个的 (r,s,z,u))"""
    inv73 = pow(73, -1, 4096)
    good, sigs = [], []
    for i, row in enumerate(rows):
        r = int(row['r'], 16)
        s = int(row['s'], 16)
        z = int.from_bytes(hashlib.sha256(row['message'].encode()).digest(), 'big') % N
        if ecdsa_verify(Q, z, r, s):
            good.append(i)
            u = ((row['tick'] - 41) * inv73) % 4096
            sigs.append((r, s, z, u))
    return good, sigs


# ---------------- 2. ECDSA HNP ----------------
def hnp_matrix(A, C, m, S):
    dim = m + 2
    M = IntegerMatrix(dim, dim)
    for i in range(m):
        M[i, i] = N * S
    for i in range(m):
        M[m, i] = A[i] * S
        M[m + 1, i] = C[i] * S
    M[m, m] = 1
    M[m + 1, m + 1] = N
    return M


def recover_d(sigs):
    m = len(sigs)
    A, C = [], []
    for (r, s, z, u) in sigs:
        si = inv(s, N)
        A.append(r * si % N)
        C.append((z * si - (u << 244) - HALF) % N)
    S = 1 << 12
    M = hnp_matrix(A, C, m, S)
    LLL.reduction(M)
    for row in range(M.nrows):
        for col in (m, m + 1):
            v = int(M[row, col])
            for d in (v % N, (-v) % N):
                if not (1 <= d < N):
                    continue
                ok = True
                for (r, s, z, u) in sigs:
                    k = (z + r * d) * inv(s, N) % N
                    if k == 0 or (k >> 244) != u:
                        ok = False
                        break
                if ok:
                    return d
    return None


# ---------------- 5. Coppersmith ----------------
def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                r[i + j] += ai * bj
    return r


def poly_pow(a, k):
    r = [1]
    for _ in range(k):
        r = poly_mul(r, a)
    return r


def int_roots(coeffs):
    import sympy as sp
    x = sp.Symbol('x')
    try:
        poly = sum(int(c) * x ** i for i, c in enumerate(coeffs))
        rs = sp.roots(sp.Poly(poly, x))
    except Exception:
        return []
    out = []
    for r in rs:
        try:
            if r.is_Integer:
                out.append(int(r))
        except Exception:
            pass
    return out


def coppersmith(f, Nmod, Xv, m, t):
    d = len(f) - 1
    polys = []
    for i in range(m + 1):
        fi = poly_pow(f, i)
        coef = Nmod ** (m - i)
        for j in range(d):
            polys.append([0] * j + [c * coef for c in fi])
    fm = poly_pow(f, m)
    for i in range(t):
        polys.append([0] * i + list(fm))

    dim = len(polys)
    maxdeg = max(len(p) for p in polys) - 1
    dim = max(dim, maxdeg + 1)
    M = IntegerMatrix(dim, dim)
    for r, p in enumerate(polys):
        for c, coef in enumerate(p):
            if coef:
                M[r, c] = coef * (Xv ** c)
    LLL.reduction(M)
    out = []
    for r in range(dim):
        coeffs = []
        for c in range(dim):
            v = int(M[r, c])
            xc = Xv ** c
            coeffs.append(v // xc if xc else v)
        while coeffs and coeffs[-1] == 0:
            coeffs.pop()
        if len(coeffs) >= 2:
            out.extend(int_roots(coeffs))
    return sorted(set(out))


# ---------------- main ----------------
def main():
    case = json.load(open(os.path.join(ATT, 'case.json')))
    rows = [json.loads(l) for l in open(os.path.join(ATT, 'capture.jsonl')) if l.strip()]
    Q = (int(case['primary_public_key']['x'], 16), int(case['primary_public_key']['y'], 16))

    print("[1] 确定性筛选真签名 ...")
    good, sigs = select_real_signatures(rows, Q)
    print("    真签名 %d/%d 条，z = sha256(message)" % (len(good), len(rows)))

    print("[2] ECDSA HNP 恢复私钥 ...")
    d = recover_d(sigs)
    if d is None:
        print("    HNP 失败")
        return 1
    print("    d = %#x" % d)
    assert ec_mul(d, G) == Q, "d 与公钥不符"
    print("    校验 d*G == primary_public_key ✓")

    print("[3] fault_capsule: 暴力 strap (16bit) ...")
    fc = case['fault_capsule']
    prefix = b"QF18/fault-channel/v1"
    d32 = d.to_bytes(32, 'big')
    plain = None
    for strap in range(65536):
        k = hashlib.sha256(prefix + d32 + strap.to_bytes(2, 'big')).digest()
        try:
            plain = AESGCM(k).decrypt(bytes.fromhex(fc['nonce']),
                                      bytes.fromhex(fc['ciphertext_and_tag']),
                                      fc['aad'].encode())
            print("    strap = %d (0x%04x)" % (strap, strap))
            break
        except Exception:
            continue
    if plain is None:
        print("    fault_capsule 解不开")
        return 1
    fcd = json.loads(plain)

    print("[4] RSA-CRT 故障分解 (n 1024bit) ...")
    n1 = int(case['rsa_bootloader']['n'], 16)
    e1 = case['rsa_bootloader']['e']
    w1 = int(case['rsa_bootloader']['wrapped_key'], 16)
    msg = int(fcd['message'], 16)
    sg = int(fcd['signature_good'], 16)
    sf = int(fcd['signature_faulty'], 16)
    g1 = math.gcd(pow(sg, e1, n1) - msg, n1)
    g2 = math.gcd(pow(sf, e1, n1) - msg, n1)
    p1 = g1 if 1 < g1 < n1 else g2
    if not (1 < p1 < n1):
        print("    分解失败")
        return 1
    q1 = n1 // p1
    print("    p = %#x..." % p1)
    key1 = pow(w1, pow(e1, -1, (p1 - 1) * (q1 - 1)), n1)
    kb1 = key1.to_bytes((key1.bit_length() + 7) // 8, 'big')
    print("    archive key = %s" % kb1.hex())

    print("[5] boot_capsule 解密 ...")
    boot = json.loads(AESGCM(kb1).decrypt(bytes.fromhex(case['boot_capsule']['nonce']),
                                          bytes.fromhex(case['boot_capsule']['ciphertext_and_tag']),
                                          case['boot_capsule']['aad'].encode()))
    n2 = int(boot['n'], 16)
    e2 = boot['e']
    w2 = int(boot['wrapped_key'], 16)
    known = boot['partial_factor']['known_low_bits']
    plow = int(boot['partial_factor']['value'], 16)
    SH = 1 << known
    Xv = 1 << (512 - known)
    print("    第二把 RSA: n 1024bit，已知素数低 %d 位" % known)
    inv_sh = pow(SH, -1, n2)
    f = [(plow * inv_sh) % n2, 1]
    p2 = None
    for (m, t) in [(4, 6), (5, 8), (6, 9)]:
        for x0 in coppersmith(f, n2, Xv, m, t):
            if x0 > 0:
                cand = plow + SH * x0
                if cand > 1 and n2 % cand == 0:
                    p2 = cand
                    break
        if p2:
            print("    Coppersmith 命中 (m=%d,t=%d)" % (m, t))
            break
    if not p2:
        print("    第二把 RSA 分解失败")
        return 1
    q2 = n2 // p2
    key2 = pow(w2, pow(e2, -1, (p2 - 1) * (q2 - 1)), n2)
    kb2 = key2.to_bytes((key2.bit_length() + 7) // 8, 'big')
    print("    archive key = %s" % kb2.hex())

    print("[6] sealed_payload 解密 ...")
    sp = case['sealed_payload']
    flag = AESGCM(kb2).decrypt(bytes.fromhex(sp['nonce']),
                               bytes.fromhex(sp['ciphertext_and_tag']),
                               sp['aad'].encode()).decode()
    print()
    print("=" * 60)
    print("FLAG:", flag)
    print("=" * 60)
    return 0


if __name__ == '__main__':
    sys.exit(main())
