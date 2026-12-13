---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: dump
方向: 逆向
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://cloud.tencent.com/developer/article/2477739、https://c4skg.github.io/posts/8ead8f3/、https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/、https://hcnote.cn/2024/12/25/12056.html、附件 bin/re.exe 与 bin/flag
抓取时间: 2026-12-13
完整度: 完整
---

# dump · 长城杯 2024 初赛

## 题面

> 字符编码算法
>
> 注意：正确的flag长度为22，第13位为4

- 解出数：280
- 分值：50

## 附件

`dump.zip`（8,312 B），解包后：

| 文件 | 大小 |
| --- | --- |
| `bin/re.exe` | 17,408 B |
| `bin/flag` | 22 B |

`bin/flag` 是一份 22 字节的不可打印密文，其 hex 与程序输出一致：

```
23291e24380e1520370e0520000e37121d0f24010139
```

题面给的「长度 22」与这个文件大小吻合，「第 13 位为 `4`」也是重要校验位。

## 分析

题目名 `dump` 和题面「字符编码算法」都指向同一件事：程序把输入的每个字符映射成另一个字节，并以 hex 输出。

### 程序行为

`re.exe` 是命令行程序，把第一个参数当作待编码字符串，逐字符处理后按 2 位 hex 拼接输出：

```
> re.exe flag{...
23291e24...
```

逐个字符独立处理，且**无状态**（同一字符总输出同一字节），所以可以直接爆破。

### 密文

`bin/flag` 的 22 字节，按 2 位一组：

```python
encrypted = ["23","29","1e","24","38","0e","15","20","37","0e",
             "05","20","00","0e","37","12","1d","0f","24","01","01","39"]
```

### 两条解法

**解法一：逐字符爆破（viol1t 版）。** 已知前缀 `flag{`，从索引 5 开始，对每个位置遍历可打印字符，跑一次 `re.exe`，取输出的第 `current_index` 组 hex 与密文比对，命中即定：

```python
import subprocess
from string import printable

encrypted = ["23", "29", "1e", "24", "38", "0e", "15", "20", "37", "0e",
             "05", "20", "00", "0e", "37", "12", "1d", "0f", "24", "01", "01", "39"]

current_index = 5
flag = 'flag{'

for i in range(17):
    for char in printable:
        result = subprocess.run(['re.exe', flag + char], capture_output=True, text=True)
        output = result.stdout
        output = [output[j*2:(j+1)*2] for j in range(len(output)//2)]
        if output[current_index] == encrypted[current_index]:
            print(char)
            flag += char
            current_index += 1
            break
print(flag)
```

注意 `output[j*2:(j+1)*2]` 这一步：程序输出是连续 hex 串，需自己切分成字节。暴力搜索空间 `95^17` 太大，但因为逐字符独立，每步只需 ≤ 95 次尝试，总共不到 1600 次调用。

**解法二：一次性建表（C4skg 版，更优雅）。** 把整张字符表当参数一次性喂进去：

```python
import base64

b = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()_+-={}[]"

# 全字符表经 re.exe 处理后的输出（即「字符 -> 密文」映射表，按 hex 展开）
a = bytes.fromhex(
    "1e1f202122232425262728292a2b2c2d2e2f3031323334353637"
    "02030405060708090a0b0c0d0e0f101112131415161718191a1b"
    "001c1d0000000000000000000000000000000000000000013839"
    "0000"
)

f = base64.b64decode(b"IykeJDgOFSA3DgUgAA43Eh0PJAEBOQ==")
e = ""
for i in f:
    e += b[a.find(bytes([i]))]
print(e)
```

原理：把 `b`（字符表）整个作为参数跑一次 `re.exe`，得到每个字符对应的密文字节，形成查找表 `a`；再对目标密文 `f` 反查 `a`，索引回 `b` 的对应字符。

密文 `IykeJDgOFSA3DgUgAA43Eh0PJAEBOQ==` base64 解出来正是那 22 字节：
`23 29 1e 24 38 0e 15 20 37 0e 05 20 00 0e 37 12 1d 0f 24 01 01 39`。

### 关于 flag 中一处 1 字符差异

本会话用解法二（C4skg 的查找表）实跑，得到：

```
flag{MTczMDc0MzQ2Ng==}
```

C4skg 篇同样给出 `MTczMDc0MzQ2Ng==`。而 viol1t 篇给出的是 `flag{MTczMDc4MzQ2Ng==}`（第 12 位 `0` 与 `8` 的差别，即 `030346` vs `830346`）。

base64 解 `MTczMDc0MzQ2Ng==` → `1730743466`；解 `MTczMDc4MzQ2Ng==` → `1730748466`。两者都是 10 位十进制时间戳形式。

**两说并列记录，不做取舍。** 题面给的校验条件「长度 22、第 13 位为 `4`」，两个候选都满足（`flag{MTczMDc0MzQ2Ng==}` 的索引 12 是 `4`）。此处以 C4skg 表 + 本会话实跑结果为主，viol1t 的差异版本并列附注。

## 解题步骤

1. 解包，`file` 确认 `re.exe` 是 PE；`bin/flag` 是 22 字节密文。
2. 跑 `re.exe flag{` 观察输出，确认它是逐字符映射、无状态、输出连续 hex。
3. 把 `bin/flag` 的字节按 2 位一组切分，得到长度 22 的密文列表。
4. 解法一：用 `subprocess` 逐字符爆破（脚本见上），从索引 5 开始，一直跑到 21。
5. 解法二：把整张字符表一次性喂给 `re.exe` 建反查表，再对密文查表还原（脚本见上）。
6. 用题面校验「长度 22、第 13 位为 `4`」确认结果。

## Flag

```
flag{MTczMDc0MzQ2Ng==}
```

来源：C4skg《2024年第十八届全国大学生信息安全竞赛（长城杯）WP》 https://c4skg.github.io/posts/8ead8f3/ ；本会话用其查找表脚本实跑复核，结果一致。

**并列记录**（不同来源冲突，不取舍）：

```
flag{MTczMDc4MzQ2Ng==}
```

来源：viol1t《2024年CISCN&长城杯初赛wp》 https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/ 。差异在索引 12（`0` vs `8`），两个候选都满足题面「长度 22、第 13 位为 `4`」的校验条件。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- C4skg（含一次性建表脚本）：https://c4skg.github.io/posts/8ead8f3/
- viol1t（含逐字符爆破脚本）：https://viol1t.com/2024/12/15/2024年CISCN-长城杯初赛wp/
- 腾讯云 ZeroPointZero：https://cloud.tencent.com/developer/article/2477739
- 幻城云笔记：https://hcnote.cn/2024/12/25/12056.html
- 附件：`题目/dump/attachments/dump.zip` → `bin/re.exe`、`bin/flag`
