---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: 21_steps
方向: Crypto
来源: https://github.com/CTF-Archives/2024-qwbs8, https://cn-sec.com/archives/3354853.html, https://cn-sec.com/archives/3363093.html, https://blog.xmcve.com/2024/11/04/强网杯2024-Writeup, https://blog.s1um4i.com/2024-QWBCTF, https://dexterjie.github.io/2024/11/04/赛题复现/2024强网杯, https://cn-sec.com/archives/3364589.html
抓取时间: 2026-12-13
完整度: 完整
---

# 21_steps（Crypto · 强网杯 2024 初赛）

## 题面

> weight it in 21 steps!

## 分析

题目要求「用 21 步算出 128 bit 整数的汉明重量」。步数计费规则（见 task.py）：

- `>>`、`<<`、`+`、`-`、`&`、`^` 每次 **1 步**；
- `*`、`/`、`%` 每次 **3 步**；
- 总共 100 次随机 128 bit 输入全部正确才给 flag。

思路来自经典的分组按位与归约（StackOverflow「How to count the number of set bits in a 32-bit integer」一类的 SWAR 算法）：

1. `B = (A>>1) & 0x5555...55`，`A = A - B`（每 2 bit 一组，得到该组 1 的个数）；
2. `A = (A & 0x3333...33) + ((A>>2) & 0x3333...33)`（每 4 bit 一组）；
3. 之后每组位宽已经足够容纳计数，**可以直接相加，不再需要掩码**——这是能在 21 步内完成的关键；
4. 依次 `A += A>>4`、`A += A>>8`、`A += A>>16`、`A += A>>32`、`A += A>>64`，最后 `A &= 127`。

计量：`>>`+`&`+`-` = 3 步；`&`+`>>`+`&`+`+` = 4 步；再 `>>`+`&`+`+` = 3 步；`A&0xF0F0...` 之后连续 5 个 `>>`+`+` = 10 步；最后 `&127` = 1 步。合计 21 步整。

## 题目源码（task.py）

```
import re
import random
from secrets import flag
print(f'Can you weight a 128 bits number in 21 steps')
pattern = r'([AB]|\d+)=([AB]|\d+)(\+|\-|\*|//|<<|>>|&|\^|%)([AB]|\d+)'

command = input().strip()
assert command[-1] == ';'
assert all([re.fullmatch(pattern, i) for i in command[:-1].split(';')])

step = 21
for i in command[:-1].split(';'):
    t = i.translate(str.maketrans('', '', '=AB0123456789'))
    if t in ['>>', '<<', '+', '-', '&', '^']:
        step -= 1
    elif t in ['*', '/', '%']:
        step -= 3
if step < 0:exit()

success = 0
w = lambda x: sum([int(i) for i in list(bin(x)[2:])])
for _ in range(100):
    A = random.randrange(0, 2**128)
    wa = w(A)
    B = 0
    try : exec("global A; global B;" + command)
    except : exit()
    if A == wa:
        success += 1

if success == 100:
    print(flag)
```


## 本地测试脚本

```
w = lambda x: sum([int(i) for i in list(bin(x)[2:])])
A=307841650595242525000004472218706432542
print(w(A))

A = (A & 0x55555555555555555555555555555555) + ((A >> 1) & 0x55555555555555555555555555555555)
print(bin(A))

print(bin((A >> 2) & 0x33333333333333333333333333333333))
print(bin(A & 0x33333333333333333333333333333333))
A = (A & 0x33333333333333333333333333333333) + ((A >> 2) & 0x33333333333333333333333333333333)
print(bin(A))

A = (A & 0x0F0F0F0F0F0F0F0F0F0F0F0F0F0F0F0F) + ((A >> 4) & 0x0F0F0F0F0F0F0F0F0F0F0F0F0F0F0F0F)
print(bin(A))

A = (A & 0x00FF00FF00FF00FF00FF00FF00FF00FF) + ((A >> 8) & 0x00FF00FF00FF00FF00FF00FF00FF00FF)
print(bin(A))

A = (A ) + ((A >> 16))
print(bin(A))

A = (A ) + ((A >> 32) )
print(bin(A))

A = (A ) + ((A >> 64))
A=A&127
print(bin(A))
print(A)
```


## 最终提交的 command

```
B=A>>1;B=B&113427455640312821154458202477256070485;A=A-B;B=A&68056473384187692692674921486353642291;A=A>>2;A=A&68056473384187692692674921486353642291;A=A+B;B=A>>4;A=A+B;A=A&20016609818878733144904388672456953615;B=A>>8;A=A+B;B=A>>16;A=A+B;B=A>>32;A=A+B;B=A>>64;A=A+B;A=A&127;
```


另一种等价的 21 步写法（S1uM4i，末步用 `%255`）：

```
B=A>>1;B=B&113427455640312821154458202477256070485;A=A&113427455640312821154458202477256070485;A=A+B;B=A>>2;B=B&68056473384187692692674921486353642291;A=A&68056473384187692692674921486353642291;A=A+B;B=A>>4;B=B&20016609818878733144904388672456953615;A=A&20016609818878733144904388672456953615;A=A+B;A=A%255;
```


## flag

`flag{you_can_weight_it_in_21_steps!}`（or4nge 题解给出）。
