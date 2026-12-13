---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: fffffhash
方向: 密码学
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://cloud.tencent.com/developer/article/2477739、https://suhanhan-cpu.github.io/2024/12/21/2024 CISCN x 长城杯铁人三项 初赛 WriteUp/、https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/、https://hcnote.cn/2024/12/25/12056.html、附件 fffffhash.py
抓取时间: 2026-12-13
完整度: 完整
---

# fffffhash · 长城杯 2024 初赛

## 题面

> 听说hash函数不可逆？我不信

- 解出数：177
- 分值：52

## 附件

`fffffhash.zip`（463 B），解包后为 `fffffhash.py`（492 B）。

## 分析

附件是完整加密脚本，本质是 **FNV-1a 128 位变体**（参考 https://ctf-wiki.org/crypto/hash/fnv/ ）：

```python
base_num = 0x6c62272e07bb014262b821756295c58d
x        = 0x0000000001000000000000000000013b
MOD      = 2**128

def giaogiao(hex_string):
    base_num = 0x6c62272e07bb014262b821756295c58d
    for i in hex_string:
        base_num = (base_num * x) & (MOD - 1)
        base_num ^= i
    return base_num

giao = 201431453607244229943761366749810895688
hex_string = int(input(), 16)
s = long_to_bytes(hex_string)
if giaogiao(s) == giao:
    print(os.getenv('FLAG'))
```

提示语故意写成 `1geiwoligiaogiao`。

**关键差别**：标准 FNV 是 `hash = hash * prime mod 2^128`，这里先 `& (MOD-1)` 再 `^= i`——**异或发生在模约减之后**，所以不能当纯线性问题解，每一步异或都引入误差。

### 攻击思路：把异或当加法，用误差项造格

设明文长度为 `n`，把每步 `^i` 拆成 `+w_i`（`w_i` 是与进位/取反相关的有界误差，落在 `[0, 256]`）。展开后：

```
b_n = b_0 · x^n + w_0·x^(n-1) + w_1·x^(n-2) + ... + w_(n-1)
```

两侧对 `MOD` 取模，得到 `w` 的线性关系。`w_i` 都很小（≤ 255），这就是一个**短向量问题**：在模 `2^128` 下找一组 `(w_0..w_(n-1))` 使 `b_n - b_0·x^n ≡ Σ w_i·x^(n-1-i)`。

**造格（viol1t 版，列向量 + 权重）：**

```python
from Crypto.Util.number import long_to_bytes

BASE_STATE = 0x6c62272e07bb014262b821756295c58d
MULTIPLIER = 0x0000000001000000000000000000013b
MODULO     = 2**128
TARGET_VALUE = 201431453607244229943761366749810895688

BYTE_LENGTH = 20
matrix_columns = [MULTIPLIER**(BYTE_LENGTH - i - 1) for i in range(BYTE_LENGTH)] \
               + [-(TARGET_VALUE - BASE_STATE * MULTIPLIER**BYTE_LENGTH), MODULO]
matrix = Matrix.column(matrix_columns).augment(
             identity_matrix(BYTE_LENGTH + 1).stack(vector([0] * (BYTE_LENGTH + 1))))

scaling_factors = [2**256] + [2**8] * BYTE_LENGTH + [2**16]
weight_matrix = Matrix.diagonal(scaling_factors)
matrix = matrix * weight_matrix

matrix = matrix.BKZ() / weight_matrix

for row in matrix:
    if row[0] == 0 and abs(row[-1]) == 1:
        candidate_vector = row[1:-1] * row[-1]
        break

current_state = BASE_STATE * MULTIPLIER
next_target = (BASE_STATE * MULTIPLIER**BYTE_LENGTH +
               candidate_vector[0] * MULTIPLIER**(BYTE_LENGTH - 1)) % MODULO
recovered_bytes = []

for index in range(BYTE_LENGTH):
    for possible_byte in range(256):
        new_state = ((current_state ^ possible_byte) *
                     MULTIPLIER**(BYTE_LENGTH - index - 1)) % MODULO
        if new_state == next_target:
            recovered_bytes.append(possible_byte)
            next_target = (next_target + candidate_vector[index + 1] *
                           MULTIPLIER**(BYTE_LENGTH - index - 2)) % MODULO \
                           if index < BYTE_LENGTH - 1
        else:
            current_state = (current_state ^ possible_byte) * MULTIPLIER % MODULO
            break

print(bytes(recovered_bytes).hex())
```

权重 `[2^256] + [2^8]*n + [2^16]` 的含义：让误差列在短向量里占主导，模数列缩放 `2^16`，最后一列保证 `row[-1]` 归一化到 `±1`。

### suhanhan 版（长度爆破解法，覆盖更全）

去年的同系列题用中间相遇，极限 7 位；本题不知长度，改「格攻击 + 爆破长度」。Sage：

```python
b0   = 0x6c62272e07bb014262b821756295c58d
x    = 0x0000000001000000000000000000013b
giao = 201431453607244229943761366749810895688
MOD  = 2**128

for num in trange(1, 50):
    B = [giao]
    tmp, S = [], []
    for i in range(num - 1, -1, -1):
        tmp.append(x^i)
    tmp.append(b0 * x^num - giao)
    L = block_matrix([[identity_matrix(num + 1), Matrix(ZZ, num + 1, 1, tmp)],
                      [Matrix(ZZ, 1, num + 1), MOD]])
    Q = diagonal_matrix(ZZ, [1] * num + [128] + [2**128])
    L = L * Q
    res = L.BKZ()
    for j in res:
        if abs(j[-2]) == 128 and j[-1] == 0:
            my = j[:-2:] if j[-2] == 128 else [-t for t in j[:-2:]]
            for w in range(len(my) - 1, -1, -1):
                tmp_b = (B[-1] - my[w]) * inverse(x, MOD) % MOD
                B.append(tmp_b)
                S.append(((tmp_b * x) ^^ B[-2]) % MOD)
            if all(0 <= v <= 256 for v in S):
                print(bytes(S[::-1]).hex())
```

这段对 `num = 1..49` 逐个爆长度，输出多组候选（长度 2..20 各一行）。**踩坑点**（作者赛后补充）：`(tmp_b * x) ^^ B[-2]` 必须再 `% MOD` 限制在模意义下，否则误差累积导致解错。

### 结果

同一个 `giao` 目标值下，格攻击给出多组满足条件的明文（`2^128` 的碰撞空间里短明文有多组），公开题解中出现两组：

| 明文（hex） | 长度 | 出处 |
| --- | --- | --- |
| `1df2006d2e3362153d001f53102a7c2a0a591516` | 32 hex = 16 字节 | 腾讯云篇、幻城篇 |
| `070e092f101f387d22071b040308766d3901030d3f091d03` | 58 hex = 29 字节 | suhanhan 篇，指出这才是本题真正要求的那一组 |

**两组并列记录，不取舍。**

## 解题步骤

1. 读 `fffffhash.py`，确认是 FNV-1a 128 变体：`base_num = (base_num * x) & (MOD-1); base_num ^= i`，目标 `giao = 201431453607244229943761366749810895688`。
2. 把每步 `^i` 视作 `+w_i`（`w_i ∈ [0,256]`），展开得 `b_n = b_0·x^n + Σ w_i·x^(n-1-i)`。
3. 造格（viol1t 版）：列向量 `[x^(n-1), …, x^0, -(giao - b0·x^n), MOD]`，增广单位矩阵，右乘权重对角阵 `[2^256, 2^8×n, 2^16]`。
4. `BKZ()` 后除以权重还原，取 `row[0]==0 and abs(row[-1])==1` 的行，得到误差向量 `w`。
5. 用 `w` 反推：从 `b0·x` 出发，逐位置对 256 个候选字节试 `(state ^ byte) * x^(n-i-1) mod MOD == target`，命中即该字节；更新 `target` 后继续。
6. 长度未知时，对 `n = 1..49` 逐个重复 3–5 步（suhanhan 版），筛出所有分量落在 `[0,256]` 的候选。
7. 输出 hex 明文。

## Flag

同一目标值下有多个碰撞明文，公开题解给出两组，**并列记录，不取舍**：

```
1df2006d2e3362153d001f53102a7c2a0a591516
```

- 32 hex（16 字节）
- 来源：腾讯云开发者社区 ZeroPointZero https://cloud.tencent.com/developer/article/2477739 ；幻城云笔记 https://hcnote.cn/2024/12/25/12056.html

```
070e092f101f387d22071b040308766d3901030d3f091d03
```

- 58 hex（29 字节）
- 来源：suhanhan《2024 CISCN x 长城杯铁人三项 初赛 WriteUp》 https://suhanhan-cpu.github.io/2024/12/21/2024%20CISCN%20x%20%E9%95%BF%E5%9F%8E%E6%9D%AF%E9%93%81%E4%BA%BA%E4%B8%89%E9%A1%B9%20%E5%88%9D%E8%B5%9B%20WriteUp/ ，该文指出这一组才是本题真正要求的那一个

两组均满足 `giaogiao(s) == 201431453607244229943761366749810895688`。提交时以平台实际接受者为准，此处不做主观判定。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- 腾讯云 ZeroPointZero：https://cloud.tencent.com/developer/article/2477739
- suhanhan（含完整长度爆破 Sage 脚本）：https://suhanhan-cpu.github.io/2024/12/21/2024%20CISCN%20x%20%E9%95%BF%E5%9F%8E%E6%9D%AF%E9%93%81%E4%BA%BA%E4%B8%89%E9%A1%B9%20%E5%88%9D%E8%B5%9B%20WriteUp/
- viol1t：https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/
- 幻城云笔记：https://hcnote.cn/2024/12/25/12056.html
- FNV hash 参考：https://ctf-wiki.org/crypto/hash/fnv/
- 同类题格攻击参考：https://blog.maple3142.net/2023/09/03/downunderctf-2023-writeups/#fnv
- 附件：`题目/fffffhash/attachments/fffffhash.zip` → `fffffhash.py`
