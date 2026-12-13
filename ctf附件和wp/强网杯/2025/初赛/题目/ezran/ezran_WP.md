---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: ezran
方向: Crypto
来源: https://blog.wm-team.cn/index.php/archives/87/, https://dexterjie.github.io/2025/10/20/2025%E5%BC%BA%E7%BD%91%E6%9D%AF/, https://lst4r-max.github.io/2025/11/08/强网杯 2025 wp/, https://iyheart.github.io/2025/11/26/CTFblog/write_up系列blog/2025年/2025-强网杯S9-wp
抓取时间: 2026-12-13
完整度: 完整
---

# ezran / Crypto

## 题面
> 一道简单的随机数预测，大概

## 题目代码（`submit/task.py` 核心）

```python
for i in range(3108):
    r1 = getrandbits(8)
    r2 = getrandbits(16)
    x = (pow(r1, 2 * i, 257) & 0xff) ^ r2
    gift += long_to_bytes(x, 2)

m = list(flag)
for i in range(2025):
    shuffle(m)
c = "".join(...)   # 按打乱后的位置拼接
```

即：3108 轮，每轮泄露 `(r1^(2i) mod 257) & 0xff` 与 `r2` 的 XOR（2 字节），最后对 flag 的字符列表做 2025 次 `random.shuffle`。

## 分析

### 1. `& 0xff` 只砍掉低位，高位是完整的
257 是素数。当 `(r1, 257) = 1` 时，欧拉判别法给出 `r1^128 ≡ ±1 (mod 257)`，所以 `2i` 走一圈 64 步就回到周期上：**i 为 64 的倍数时 `pow(r1, 2i, 257)` 只会取 1 或 256**（二进制 `0b1` / `0b100000000`），此时 `& 0xff` 只影响 `r2` 的最低位 → 那 2 字节里能拿到 `r2` 的**高 15 位**；其余轮次能拿到 `r2` 的**高 8 位**。

3108 × 8 = 24,864 bit，远超 MT19937 需要的 19,968 bit，所以数据量足够。

### 2. 拼出 GF(2) 线性方程组
每轮的已知量都是 MT19937 输出的某一批 bit 的线性组合（`getrandbits(8)` 取低 8 bit，`getrandbits(16)` 取低 16 bit，右移 8 / 1 位）。于是可以列 19968×19968 的 GF(2) 矩阵 L 与右端 R，解 `L · s = R`（s = MT state）。

DexterJie 用 `gf2bv`：

```python
from gf2bv import LinearSystem
from gf2bv.crypto.mt import MT19937
ls = LinearSystem([32] * 624)
# 注意必须 append mt[0] ^ 0x80000000 这一项
```

iyheart 用 sage 的 `matrix(GF(2), ...)` + `L.solve_left(R)`，并额外处理**多解**：

```python
s0 = L.solve_left(R)
d  = L.left_kernel().dimension()      # 实际 d = 4
basis = L.left_kernel().basis()
for coeff in itertools.product([0, 1], repeat=d):
    s = s0 + sum(c * b for c, b in zip(coeff, basis))
    ...                                # 逐个验证
```

### 3. 重放随机流，逆 shuffle
拿到 state 后：
1. `setstate` 复原；
2. 按原顺序跑 3108 次 `getrandbits(8) + getrandbits(16)`（消耗掉）；
3. 再做 2025 次 `random.shuffle(idx)`（`idx = list(range(len(flag)))`）得到最终置换；
4. 用置换把密文还原成明文。

验证方式：还原出的串里含 `flag` 即停止。

iyheart 的还原核心：

```python
x = list(range(len(ct)))
for _ in range(2025):
    shuffle(x)
out = [''] * len(ct)
for i, pos in enumerate(x):
    out[pos] = ct[i]
```

### 4. gift 解包细节
`long_to_bytes(x, 2)` 每项固定 2 字节，大端。DexterJie 提示：每个 2 字节取 `>> 8` 得高字节（16 位里高 8 位）；重放时注意首项特殊（15 位）。

## 脚本
`exp.sage`（GF(2) 解 + 重放 + 逆 shuffle）。

## flag
```
flag{7hE_numbEr_0f_biT5_i5_Enou9h_@L5o_ThE_r4nk_must_3n0ugh}
```

附 iyheart WP 中记录的密文 `ct`：

```
')9Lsu_4s_eb__otEli_nhe_tes5gii5sT@omamkn__ari{efm0__rmu_nt(0Eu3_En_og5rfoh}nkeoToy_bthguuEh7___u'
```

## 备注
- 三个独立队伍（W&M、DexterJie、iyheart）得出一致结论：核心是「i%64==0 时 +15 bit」这个观察；否则 3108×8 不够、也无法唯一确定 state。
- 解可能有多个（kernel 维数 4 时是 16 组），必须逐个重放验证。
