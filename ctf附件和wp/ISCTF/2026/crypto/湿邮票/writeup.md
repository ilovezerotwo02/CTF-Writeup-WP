# ISCTF 2026 — Crypto「湿邮票」Writeup

## Flag

```
ISCTF{w3t_st4mp_r3sult4nt_l4tt1c3_ch4s3}
```

## 题面

RSA-1024，`e = 3`，明文结构：

```
M = (batch << 384) | (m << 64) | r
     128 bit          320 bit     64 bit 随机
```

电报 #1、#2 是同一 m 的重发：batch 加 1，r 不同。电报 #3（菜谱）是干扰项，用不上。

## 分析

两条明文的关系：

```
M2 = M1 + 2^384 + δ,    δ = r2 − r1,   |δ| < 2^64
```

M1 约 512 bit，M1³ 远大于 n，不能直接开方。这是 **Coppersmith 短填充攻击（short pad attack）+ Franklin–Reiter 相关消息攻击**的标准组合：

1. **消去 x 求 δ**：
   `g1(x) = x³ − c1`，`g2(x, y) = (x + 2^384 + y)³ − c2`。
   对 x 求结式 `R(y) = Res_x(g1, g2)`，得到 y 的 9 次多项式，`R(δ) ≡ 0 (mod n)`。
   界：`|δ| < 2^65 ≪ n^{1/9} ≈ 2^113`，可用 Coppersmith 求小根。
2. **Franklin–Reiter 求 M1**：
   已知 δ 后，`x³ − c1` 与 `(x + 2^384 + δ)³ − c2` 在 Z_n[x] 上的 gcd 是 `x − M1`。
3. 从 M1 取中间 320 bit 即 40 字节原文。

## Coppersmith 实现（无 Sage）

本机没有 Sage，用 `python-flint` 的 `fmpz_mat.lll()` 手搭 Howgrave-Graham 格：

- 多项式族：`n^{m−i} · f^i · y^j`（i < m, j < 9）以及 `f^m · y^j`；
- 列按 `X^k` 缩放（X = 2^65），LLL 后取短向量还原多项式，求整数根；
- `m = 3, t = 1` 就够了，格维数 28，2 秒出结果。

## 解题脚本

```python
import re
import sympy as sp
from flint import fmpz_mat

t = open("电报.txt", encoding="utf-8").read()
n = int(re.search(r"n = (\d+)", t).group(1))
c1, c2, c3 = [int(v) for v in re.findall(r"c\d = (\d+)", t)]
K = 1 << 384

# 1) 结式 R(y)，模 n 后首一化
x, y = sp.symbols("x y")
R = sp.resultant(x**3 - c1, (x + y + K)**3 - c2, x)
co = [int(v) % n for v in sp.Poly(R, y).all_coeffs()][::-1]      # 低次 -> 高次
d = len(co) - 1
inv = pow(co[-1], -1, n); f = [v * inv % n for v in co]

def pmul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b): r[i + j] += u * v
    return r

# 2) Coppersmith
X = 1 << 65
def coppersmith(m, t):
    polys, fi = [], [1]
    for i in range(m):
        for j in range(d): polys.append([0]*j + [v * n**(m-i) for v in fi])
        fi = pmul(fi, f)
    for j in range(t): polys.append([0]*j + fi)
    D = max(map(len, polys))
    B = fmpz_mat([[(p[k] if k < len(p) else 0) * X**k for k in range(D)] for p in polys]).lll()
    for r in range(3):
        h = [int(B[r, k]) // X**k for k in range(D)]
        for rt in sp.roots(sp.Poly(h[::-1], y), filter="Z"):
            if sum(f[k] * pow(int(rt), k, n) for k in range(d + 1)) % n == 0:
                return int(rt)

delta = coppersmith(3, 1)
print("delta =", delta)            # -5672815899895651976

# 3) Franklin–Reiter：Z_n[x] 上的多项式 gcd
def pmod(a, b):
    a = a[:]; inv = pow(b[-1], -1, n)
    while len(a) >= len(b):
        q = a[-1] * inv % n; s = len(a) - len(b)
        for i in range(len(b)): a[s+i] = (a[s+i] - q * b[i]) % n
        while a and a[-1] == 0: a.pop()
    return a
def pgcd(a, b):
    while b: a, b = b, pmod(a, b)
    return a

z = K + delta
g = pgcd([(-c1) % n, 0, 0, 1], [(z**3 - c2) % n, 3*z*z % n, 3*z % n, 1])
M1 = (-g[0]) * pow(g[1], -1, n) % n
print(hex(M1 >> 384))
print(((M1 >> 64) & ((1 << 320) - 1)).to_bytes(40, "big"))
```

输出：

```
delta = -5672815899895651976
0x11bc1dfe6babeb1efe4741a9a4b5658a          ← 原件的投递流水号
b'ISCTF{w3t_st4mp_r3sult4nt_l4tt1c3_ch4s3}'
```

## 要点

- 「重发 + 随机填充短」= short pad attack，条件是填充差 `< n^{1/e²}`（e=3 时约 n^{1/9}）；
- flag 本身就点了题：wet stamp → resultant → lattice。
