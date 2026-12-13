---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: LWEWL
方向: 密码学
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://suhanhan-cpu.github.io/2024/12/21/2024 CISCN x 长城杯铁人三项 初赛 WriteUp/、附件 task.sage
抓取时间: 2026-12-13
完整度: 摘要
---

# LWEWL · 长城杯 2024 初赛

## 题面

> Do you know LWE?

- 解出数：6
- 分值：400

## 附件

`lwewl.zip`（1,207,762 B），解包后：

| 文件 | 大小 |
| --- | --- |
| `task.sage` | 3,129 B |
| `lwe_public_key.sobj` | 1,054,811 B |
| `lwe_ciphertext.sobj` | 141,376 B |
| `rlwe_ciphertext.sobj` | 7,842 B |

第二段（RLWE）用 Sage 的对象序列化 `.sobj` 下发。

## 分析

本题 6 队解出。附件 `task.sage` 是完整加密脚本。

### 参数

```python
lwe_dimension          = 2**9                                    # 512
lwe_num_samples        = 2**9 + 2**6 + 2**5 + 2**2               # 612
lwe_plaintext_modulus  = next_prime(256)                         # 257
lwe_ciphertext_modulus = next_prime(1048576)                     # 1048583
rlwe_dim               = 64
rlwe_modulus           = getPrime(128)
```

flag 去头尾后对半分：`flag1 = flag[5:-1][:len//2]`、`flag2` 为余下部分。

### 第一段：LWE

```python
def lwe_encrypt(self, message):
    a = distribution(0, q-1, lwe_dim)
    e = distribution(-15, 15, 1)[0]
    return a, sum(a[i]*sk[i] for i in range(lwe_dim)) + message + e * lwe_plaintext_modulus

def encrypt(self, message, pub1, pub2):
    const = vector(ZZ, distribution(-1, 1, lwe_num_samples))     # 612 个 {-1,0,1}
    e = distribution(-15, 15, 1)[0]
    c1 = const * matrix(GF(q), pub1)                             # 1×612 · 612×512
    c2 = const * vector(GF(q), pub2) + message + e * 257
    return c1, c2
```

`lwe_keygen` 生成 612 组 `(A_i, B_i)`，满足 `A·s + 257·E = B`（`A` 是 612×512，`B` 是 612×1）。密文里 `c1 = const·A mod q`、`c2 = const·B + message + 257e`。

直接把 `A` 当 LWE 格去规约求 `s` 是行不通的（612×512，LLL 能力不够）。题解作者的思路是**反过来先求 `const`**：

1. `A` 不满秩，秩亏约 100（`rank(A) ≈ 412`）。对 `c1 = const·A` 做最小二乘只得特解 `c0`，通解为 `c = c0 + t·K`，`K` 是 `A` 的左核空间基（约 100×612）。
2. 造格：

   ```
   L = [ K      (100×612) ]
       [ c0     (1×612)   ]
       [ q·I    (612×612) ]
   ```

   存在整数向量 `(t1..t100, 1, k1..k612)` 使 `(…)·L = c`。
3. `const` 的分量都是 `{-1,0,1}`（非常短），**BKZ 求 L 的短向量**就能恢复 `const`。
4. 得到 `const` 后：`c2 - const·B ≡ message + 257e (mod q)`，除以 257 取整即得明文字符。

### 第二段：RLWE

```python
P.<x> = PolynomialRing(Zmod(rlwe_modulus))
while True:
    c = distribution(0, rlwe_modulus-1, rlwe_dim) + [1]
    f = sum(c[i]*x^i for i in range(rlwe_dim+1))
    PR = P.quo(f)
    if f.is_irreducible(): break
a = distribution(0, rlwe_modulus-1, rlwe_dim)
e = distribution(-5, 5, rlwe_dim)          # 误差极小，每个系数 ∈ [-5,5]
b = PR(a) * PR(s) + PR(e)                  # s 就是 flag 字节
```

商环 `Zmod(q')[x]/(f)` 上已知 `a`、`b`，求 `s`。`e` 的系数在 `[-5,5]` 里，是标准 RLWE —— 可用格（`b` 与 `a·s` 的差是短向量）做 LLL/BKZ 求解，或用 `e` 的界做 CVP。

题解作者（suhanhan）给出完整思路与第一段格构造，但**正文在第二段被截断，未给出最终 flag**。

## 解题步骤

1. 读 `task.sage`，确认两段参数与 flag 分割方式（`flag[5:-1]` 对半）。
2. 载入 `lwe_public_key.sobj`（`A` 612×512、`B` 612×1）与 `lwe_ciphertext.sobj`（`c1`、`c2`）。
3. 求 `A` 的左核空间基 `K`（100×612）与 `c1 = const·A` 的最小二乘特解 `c0`。
4. 造格 `L = [K; c0; q·I]`，BKZ 求短向量，恢复 `const ∈ {-1,0,1}^612`。
5. `c2 - const·B mod q` 得到 `message + 257e`，除以 257 取整得第一半 flag。
6. 载入 `rlwe_ciphertext.sobj`，取 `a`、`b`（商环元素）与模数。
7. 在 `Zmod(q')[x]/(f)` 上解 `b - a·s = e`，`e` 系数 ∈ [-5,5]，造格 LLL/BKZ 或 CVP 求 `s`。
8. `s` 的系数即第二半 flag 的字节，拼回 `flag{...}`。

第一段格构造（题解原文思路）：

```python
# K: 左核空间基 (100 x 612)，c0: c1 = const*A 的一个特解 (1 x 612)
L = block_matrix([
    [K,                          zero_matrix(ZZ, 100, 1)],
    [c0,                         matrix(ZZ, 1, 1, [1])],
    [q * identity_matrix(612),   zero_matrix(ZZ, 612, 1)],
])
short = L.BKZ()           # 短向量即 (t..., 1, const)
const = short[-1][-612:]  # 取出 const
```

## Flag

未获取。

检索到的题解（suhanhan https://suhanhan-cpu.github.io/2024/12/21/2024%20CISCN%20x%20%E9%95%BF%E5%9F%8E%E6%9D%AF%E9%93%81%E4%BA%BA%E4%B8%89%E9%A1%B9%20%E5%88%9D%E8%B5%9B%20WriteUp/ ）给出了完整的参数、LWE 段格构造思路与 RLWE 段建模，但**正文在 RLWE 求解处截断，未给出最终 flag 字面值**，故不臆造。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- suhanhan《2024 CISCN x 长城杯铁人三项 初赛 WriteUp》：https://suhanhan-cpu.github.io/2024/12/21/2024%20CISCN%20x%20%E9%95%BF%E5%9F%8E%E6%9D%AF%E9%93%81%E4%BA%BA%E4%B8%89%E9%A1%B9%20%E5%88%9D%E8%B5%9B%20WriteUp/
- 附件：`题目/LWEWL/attachments/lwewl.zip` → `task.sage`、三个 `.sobj`
