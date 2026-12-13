# ISCTF 2026 — Crypto「放羊娃？」Writeup

## Flag

```
ISCTF{Sh3ph3rd_B0y_And_Th3_R41l_F3nc3_2026}
```

## 题面

```
P30qQ2FwgUtQ3_306BTk____qu2}C{3oNsI1v_Aom43
```

提示：「放羊」→ 羊圈 → **栅栏密码**；「水果沙拉」→ 对标「凯撒沙拉」→ **凯撒类**移位，但不是普通凯撒。

## 1. 先确定栅栏

对所有栏数 / 偏移的 W 型栅栏和传统分组栅栏都解一遍，筛选「第 5 位是 `{`、末位是 `}`」的结果，只有一个同时还以 `2026}` 结尾：

```
W 型 5 栏, offset 0 → PFBCA{Tw3gk3oo_U0t_Nms_Qq3_I41q_Q3uv3_2026}
```

结构完全对，但字母被替换过：`PFBCA` 应为 `ISCTF`。

## 2. 识别「水果沙拉」移位

对任何栅栏结果做统一凯撒（26 种）都得不到 `ISCTF`，所以移位量随位置变化。

已知明文 `ISCTF` 对应密文 `PFBCA`，移位量（密文 − 明文 mod 26）为：

| 明文 | I | S | C | T | F |
|---|---|---|---|---|---|
| 密文 | P | F | B | C | A |
| 移位 | 7 | 13 | 25 | 9 | 21 |

这 5 个字母在**原始密文**中的位置是 0, 6, 17, 28, 38；只数字母（跳过数字和符号）的话是第 **0, 3, 9, 14, 20** 个字母。

代入 `shift = 7 + 2·j`（j 为密文中的字母序号）：

| j | 0 | 3 | 9 | 14 | 20 |
|---|---|---|---|---|---|
| 7+2j mod 26 | 7 | 13 | 25 | 9 | 21 |

5 个全部吻合。所以加密流程是：

1. 明文做 **5 栏 W 型栅栏**；
2. 对栅栏结果中的**字母**按出现顺序做递增凯撒：第 j 个字母右移 `7+2j`，数字和符号不动，大小写保持。

解密就是倒过来做。

## 解题脚本

```python
c = "P30qQ2FwgUtQ3_306BTk____qu2}C{3oNsI1v_Aom43"

# 1) 撤销递增凯撒
s, j = "", 0
for ch in c:
    if ch.isalpha():
        b = 65 if ch.isupper() else 97
        s += chr((ord(ch) - b - (7 + 2 * j)) % 26 + b)
        j += 1
    else:
        s += ch

# 2) W 型栅栏解密（5 栏）
def rail_decrypt(c, k):
    n, cyc = len(c), 2 * (k - 1)
    row = [(i % cyc) if (i % cyc) < k else cyc - (i % cyc) for i in range(n)]
    order = sorted(range(n), key=lambda i: (row[i], i))
    out = [""] * n
    for ch, i in zip(c, order):
        out[i] = ch
    return "".join(out)

print(s)                     # I30hF2ShpByT3_306CSh____ln2}T{3dAdR1c_Frn43
print(rail_decrypt(s, 5))    # ISCTF{Sh3ph3rd_B0y_And_Th3_R41l_F3nc3_2026}
```

## 要点

- 栅栏只换位、不改字符，所以先用 `{`、`}`、`2026` 这些不受移位影响的字符定栏数，再处理替换。
- 递增凯撒的移位量按**密文中字母的序号**算，不是按明文位置；用已知明文反推移位、再按不同的计数方式（全字符 / 仅字母、明文侧 / 密文侧）套等差数列，就能定出来。
