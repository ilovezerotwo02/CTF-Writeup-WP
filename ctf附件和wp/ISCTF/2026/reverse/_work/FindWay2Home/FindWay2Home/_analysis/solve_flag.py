#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
由 CIPHER + 路径约束直接求 flag。
decrypt: k_i = (A_{i mod L} + 9*i + 23) & 0xFF,  A_j = (13*x_j + 17*y_j) & 0xFF
         p_i  = CIPHER[i] ^ k_i
约束：L = path.size (1..40, L>=40 等价于 40)；
      A_0 由 "I" 固定 = 10-23 mod 256 = 243；
      A_{j+1}-A_j ∈ {13,-13,17,-17} mod 256（逐格移动：右/左/下/上）；
      p[0..5] == b"ISCTF{"，p[39] == ord('}')，其余 p 为可打印 ASCII。
"""
import re, sys, time

HERE = __file__.replace("\\", "/").rsplit("/", 1)[0]
s = open(HERE + "/scripts/089_Scene_Maze.rb", "r", encoding="utf-8").read()
lit = re.search(r'CIPHER = "([^"]+)"', s).group(1)
C = eval('b"' + lit + '"')
PREFIX = b"ISCTF{"
N = len(C)
DELTAS = {13, (-13) % 256, 17, (-17) % 256}
DIRNAME = {13: "R", (-13) % 256: "L", 17: "D", (-17) % 256: "U"}
A0 = ((C[0] ^ PREFIX[0]) - 23) & 0xFF
print("CIPHER len =", N, " A0 =", A0, " DELTAS =", sorted(DELTAS))

# flag 常见字符集（比 0x20..0x7e 更窄，减少伪解）
COMMON = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_{}-!?.@#$%^&*+=:;,/~<>|")
MAX_PER_L = 4000
args = sys.argv[1:]
only_L = int(args[0]) if args else None
strict_common = "--common" in args

results = []
for L in (range(1, N + 1) if only_L is None else [only_L]):
    i_for_j = [[] for _ in range(L)]
    for i in range(N):
        i_for_j[i % L].append(i)
    cnt = 0
    t0 = time.time()

    def ok_val(j, cand):
        if j == 0 and cand != A0:
            return False
        for i in i_for_j[j]:
            p = C[i] ^ ((cand + 9 * i + 23) & 0xFF)
            if p not in COMMON:
                return False
            if i < len(PREFIX) and p != PREFIX[i]:
                return False
            if i == N - 1 and p != ord("}"):
                return False
        return True

    def dfs(j, A):
        global cnt
        if cnt >= MAX_PER_L:
            return
        if j == L:
            flag = bytes(C[i] ^ ((A[i % L] + 9 * i + 23) & 0xFF) for i in range(N))
            results.append((L, tuple(A), flag))
            cnt += 1
            return
        for cand in range(256):
            if not ok_val(j, cand):
                continue
            if j > 0 and (cand - A[j - 1]) % 256 not in DELTAS:
                continue
            A.append(cand)
            dfs(j + 1, A)
            A.pop()

    dfs(0, [])
    print(f"  L={L:2d}: {cnt:5d} sols  ({time.time()-t0:.2f}s)")

print("\ntotal =", len(results))
seen = set()
for L, A, flag in results:
    if flag in seen:
        continue
    seen.add(flag)
    dirs = "".join(DIRNAME.get((A[j + 1] - A[j]) % 256, "?") for j in range(L - 1))
    print(f"  L={L:2d} dirs={dirs}  flag={flag.decode('latin1')!r}")
