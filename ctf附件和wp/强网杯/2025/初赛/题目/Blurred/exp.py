#!/usr/bin/env python3
# Blurred：收 20000 个 coin bit -> 恢复 MT19937 -> 派生 AES key 解 flag
# 依赖: sage, gf2bv, pwntools
from sage.all import *
from gf2bv import LinearSystem
from gf2bv.crypto.mt import MT19937
from pwn import *
import hashlib
from Crypto.Cipher import AES

q, n = 1342261, 1031
PR = PolynomialRing(Zmod(q), "x"); x = PR.gen()
Q = PR.quotient(x**n + 1)

def judge(h1, h2, bound=100, rng=200):
    t1 = int(h1.lift() % (x + 1)); t2 = int(h2.lift() % (x + 1))
    for i in list(range(-rng, 0)) + list(range(1, rng)):
        a, b = (t1 * i) % q, (t2 * i) % q
        if min(a, q - a) < bound and min(b, q - b) < bound:
            return 0
    return 1

def main(host, port, need=20000):
    io = remote(host, port)
    bits = []
    for _ in range(need):
        io.sendline(b'1')
        io.recvuntil(b'Hints:')
        line = io.recvline().strip()
        parts = line.split(b'] [')
        pk1 = Q(PR(eval(parts[0].decode() + ']')))
        pk2 = Q(PR(eval('[' + parts[1].decode())))
        bits.append(judge(pk1, pk2))
    io.sendline(b'2')
    io.recvuntil(b'Flag:')
    ct = bytes.fromhex(io.recvline().strip().decode())

    ls = LinearSystem([32] * 624)
    for b in bits[:19968]:
        ls.add_equation([(1 << 31) * b])     # 按 gf2bv 实际接口调整
    sol = ls.solve_all()[0]
    mt = MT19937(sol)
    outs = [mt.getrandbits(1) for _ in range(19968)]
    key = hashlib.sha256(str(mt.getrandbits(256)).encode()).digest()
    print(AES.new(key, AES.MODE_ECB).decrypt(ct))

if __name__ == '__main__':
    main('TARGET', 0)
