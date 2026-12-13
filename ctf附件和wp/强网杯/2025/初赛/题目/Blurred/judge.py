#!/usr/bin/env python3
# Blurred：用 x=-1 代入判定公钥是 GenNTRU 还是另一分支（W&M 思路）
from sage.all import *

q = 1342261
n = 1031
PR = PolynomialRing(Zmod(q), "x")
x = PR.gen()
Q = PR.quotient(x**n + 1)

def judge(h1, h2, bound=100, rng=200):
    """返回 0 表示 GenNTRU(coin=0)，1 表示另一分支"""
    t1 = int(h1.lift() % (x + 1))
    t2 = int(h2.lift() % (x + 1))
    for i in list(range(-rng, 0)) + list(range(1, rng)):
        tt1 = (t1 * i) % q
        tt2 = (t2 * i) % q
        if min(tt1, q - tt1) < bound and min(tt2, q - tt2) < bound:
            return 0
    return 1

if __name__ == "__main__":
    print("import this module and call judge(h1, h2)")
