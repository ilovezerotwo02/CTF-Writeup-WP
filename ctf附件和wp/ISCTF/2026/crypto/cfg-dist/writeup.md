# ISCTF 2026 — Crypto「cfg-dist」Writeup

## Flag

```
ISCTF{h4st4d_br04dc4st_w1th_l1n34r_p4dd1ng_1s_st1ll_c0ll4ps1ng}
```

## 附件 `cfg-dist.txt`

- `e = 3`
- 3 个节点 `n1, n2, n3`，每个节点 3 条密文；
- 每次推送明文为 `s + counter`，counter 依次为 `0x3e9 … 0x3f1`（共 9 个，连续递增）。

## 分析

题目「本意」是 Håstad 广播 + 线性填充（多个模数 CRT），但其实**单个节点就够了**：同一模数 n 下有 3 条

```
c_j = (s + a_j)^3  mod n,   j = 1,2,3，a_j 已知
```

展开：

```
(s + a)^3 − a^3 = s^3 + 3a·s^2 + 3a^2·s
```

把 `S3 = s^3, S2 = s^2, S1 = s` 当成 3 个独立未知数，就是 3 元一次方程组：

```
| 1  3a1  3a1² | |S3|   |c1 − a1³|
| 1  3a2  3a2² | |S2| = |c2 − a2³|   (mod n)
| 1  3a3  3a3² | |S1|   |c3 − a3³|
```

系数矩阵是范德蒙德型（a 互不相同），模 n 下可逆，高斯消元直接解出 `S1 = s`。最后验证 `S1³ ≡ S3`。

（也可以用 Franklin–Reiter：对 `(x+a1)^3 − c1` 和 `(x+a2)^3 − c2` 求多项式 gcd，得一次因式 `x − s`。）

## 解题脚本

```python
import re
t = open("cfg-dist.txt").read()
g = lambda k: int(re.search(rf"^{k} = ([0-9a-f]+)", t, re.M).group(1), 16)

n = g("n1")
a = [0x3e9, 0x3ea, 0x3eb]
c = [g("c1_1"), g("c1_2"), g("c1_3")]

M = [[1, 3*ai % n, 3*ai*ai % n, (ci - ai**3) % n] for ai, ci in zip(a, c)]
for col in range(3):                       # 模 n 高斯-约当消元
    inv = pow(M[col][col], -1, n)
    M[col] = [v * inv % n for v in M[col]]
    for r in range(3):
        if r != col:
            f = M[r][col]
            M[r] = [(x - f * y) % n for x, y in zip(M[r], M[col])]

s = M[2][3]
assert pow(s, 3, n) == M[0][3]
print(s.to_bytes((s.bit_length() + 7) // 8, "big"))
```

输出：

```
b'ISCTF{h4st4d_br04dc4st_w1th_l1n34r_p4dd1ng_1s_st1ll_c0ll4ps1ng}'
```

## 要点

已知差值的相关消息 + 小指数 e：同一模数下只要拿到 e 条（这里 3 条）就能线性化求解，不需要 CRT。
