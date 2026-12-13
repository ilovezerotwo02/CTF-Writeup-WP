---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: remem
方向: Reverse
来源: https://github.com/CTF-Archives/2024-qwbs8, https://blog.s1um4i.com/2024-QWBCTF
抓取时间: 2026-12-13
完整度: 完整
---

# remem（Reverse · 强网杯 2024 初赛）

## 题面

> 官方题面仅登记题目名与附件，未提供文字描述（README 原文为 None）。

## 分析

附件 `remem` 的 **ELF 头被破坏**，先按正常 ELF 文件头补回来（`e_ident` 的魔数 `\x7fELF`、class、data、version、`e_type`、`e_machine`、`e_version`、`e_entry`、`e_phoff`/`e_shoff` 等），程序即可正常被 IDA 识别。

主逻辑是一个**自生成字节码的栈式虚拟机**：输入 flag（大括号内 20 字符，包括结尾的 `}`），做端序转换后拆成 5 个 32 位无符号整数 `input[0..4]`，后续全部按 64 位无符号运算。

虚拟机指令格式为 `0F2h <imm>`、`0F0h 00 03` 这类固定长度字节序列，指令流（145 项）末尾以 `0F8h` 结束。用到的操作码语义（逐条手撕得出，原文见下）：

- `F2 00`：`x *= x`；`F2 03`：`x *= factor[n]`，`factor = [3, input[1], 6, 82, 6, 2, 13, 17, input[2], 5, 5, 88, input[2], 4, 5, 232, 35, 8, 16]`（取第 n 项）；
- `F7`：`tmp_stack.push(x); x = f7_arr[n]`，`f7_arr = [input[i] for i in [0,1,1,0,1,0,0,2,2,3,2,3,3,4,4]] + [0,0]`；
- `F0 00 03`：`a2=pop, a1=pop, push(a1+a2)`；`F1 00 03`：`push(a2-a1)`；
- `F6 03`：`check_stack.push(pop() % 0x5E2F4391)`；
- `F3 00 03`：`x = x ^ check_stack.pop() ^ enc[n]`，`enc = [0x42DB9F06, 0x35368926, 0x509A3978, 0x1EBFA92F, 0x555CC98C]`；
- `F8`：判 `x == 0`。

把这些归约后，得到 5 个模 `0x5E2F4391` 的方程（见下），联立求解即可。前三个方程只含 `a0..a2`，用 **resultant（Sylvester 矩阵行列式）** 消元先解出 `a2`，再回代解 `a0/a1/a3`；关于 `a4` 的方程是二次的，两个根都要枚举。

## 操作码语义（手撕记录）

```
case F2 00:
    x *= x

case F2 03:
    factor = [3, input[1], 6, 82, 6, 2, 13, 17, input[2], 5, 5, 88, input[2], 4, 5, 232, 35, 8, 16]
    x *= factor[现在是第几次调用 F2]

case F7:
 f7_arr: [u64] = [input[i] for i in [0, 1, 1, 0, 1, 0, 0, 2, 2, 3, 2, 3, 3, 4, 4]] + [0, 0]
                                       ^ 此数组下标从1 开始遍历，等价地，这里已经去掉了第一项
    tmp_stack.push(x)
    x = f7_arr[现在是第几次调用F7]
 
case F0 00 03:
    a2 = tmp_stack.pop()
    a1 = tmp_stack.pop()
    tmp_stack.push(a1 + a2)

case F1 00 03:
    a2 = tmp_stack.pop()
    a1 = tmp_stack.pop()
    tmp_stack.push(a2 - a1)

case F6 03:
    check_stack.push(tmp_stack.pop() % 0x5E2F4391)

case F3 00 03:
    enc = [0x42DB9F06, 0x35368926, 0x509A3978, 0x1EBFA92F, 0x555CC98C]
    x = x ^ check_stack.pop() ^ enc[现在是第几次调用F3]

case F8:
    x == 0
```


## 字节码指令流（145 项，节选）

```
0F2h, 0, 0F2h, 3, 0F7h,
0F2h, 3, 0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 0, 0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 3, 0F2h, 3, 0F7h,
0F2h, 0, 0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 3, 0F2h, 3, 0F7h,
0F2h, 0, 0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 0, 0F2h, 3, 0F7h,
0F2h, 3, 0F7h,
0F2h, 0, 0F2h, 3, 0F7h,

0F0h, 0, 3, 0F1h, 0, 3, 0F6h, 3,
0F0h, 0, 3, 0F1h, 0, 3, 0F6h, 3,
0F0h, 0, 3, 0F1h, 0, 3, 0F6h, 3,
0F0h, 0, 3, 0F0h, 0, 3, 0F6h, 3,
0F0h, 0, 3, 0F0h, 0, 3, 0F1h, 0, 3, 0F6h, 3,

0F7h, 0F3h, 0, 3, 0F3h, 0, 3, 0F3h, 0, 3, 0F3h, 0, 3, 0F3h, 0, 3, 0F8h
```


## 对拍脚本（把字节码展开成显式运算，验证语义）

```
import queue

a = [0x61616163, 0x61616164, 0x61616165, 0x61616166, 0x61616167]
tmp_stack = queue.LifoQueue()
check_stack = queue.LifoQueue()

tmp_stack.put(a[0] * a[0] * 3)

tmp_stack.put(a[0] * a[1] * 6)

tmp_stack.put(a[1] * 82)

tmp_stack.put(a[1] * 6)

tmp_stack.put(a[0] * a[0] * 2)

tmp_stack.put(a[1] * 13)

tmp_stack.put(a[0] * 17)

tmp_stack.put(a[0] * a[2] * 5)

tmp_stack.put(a[2] * a[2] * 5)

tmp_stack.put(a[2] * 88)

tmp_stack.put(a[3] * a[2] * 4)

tmp_stack.put(a[2] * a[2] * 5)

tmp_stack.put(a[3] * 232)

tmp_stack.put(a[3] * a[3] * 35)

tmp_stack.put(a[4] * 8)

tmp_stack.put(a[4] * a[4] * 16)

check_stack.put(tmp_stack.get() + tmp_stack.get() - tmp_stack.get())

check_stack.put(tmp_stack.get() + tmp_stack.get() - tmp_stack.get())

check_stack.put(tmp_stack.get() + tmp_stack.get() - tmp_stack.get())

check_stack.put(tmp_stack.get() + tmp_stack.get() + tmp_stack.get())

check_stack.put(tmp_stack.get() + tmp_stack.get() + tmp_stack.get() - tmp_stack.get())

res = 0
for i in range(5):
    res ^= (check_stack.get() % 0x10000000000000000) % 0x5E2F4391
for i in [0x42DB9F06, 0x35368926, 0x509A3978, 0x1EBFA92F, 0x555CC98C]:
    res ^= i

print(hex(res))
```


## 简化后的 5 个方程

```
88*a[1] + 6*a[0]*a[1] + -3*a[0]*a[0] mod 0x5E2F4391 == 0x42DB9F06
17*a[0] + 13*a[1] + 2*a[0]*a[0] mod 0x5E2F4391 == 0x35368926
88*a[2] + 5*a[2]*a[2] + -5*a[0]*a[2] mod 0x5E2F4391 == 0x509A3978
232*a[3] + 5*a[2]*a[2] + -4*a[2]*a[3] mod 0x5E2F4391 == 0x1EBFA92F
16*a[4]*a[4] + 8*a[4] + -35*a[3]*a[3] mod 0x5E2F4391 == 0x555CC98C
```


## 求解脚本（SageMath，resultant 消元）

```
from Crypto.Util.number import *

p = 0x5E2F4391
Zp = Zmod(p)
PR = PolynomialRing(Zp, names=[f"a_{i}" for i in range(5)])
a = PR.gens()

def resultant(f, g, x):
 return f.sylvester_matrix(g, x).det()

I0 = [
 88*a[1] + 6*a[0]*a[1] + -3*a[0]*a[0] - 0x42DB9F06,
 17*a[0] + 13*a[1] + 2*a[0]*a[0] - 0x35368926,
 88*a[2] + 5*a[2]*a[2] + -5*a[0]*a[2] - 0x509A3978,
 232*a[3] + 5*a[2]*a[2] + -4*a[2]*a[3] - 0x1EBFA92F,
 16*a[4]*a[4] + 8*a[4] + -35*a[3]*a[3] - 0x555CC98C,
]

I = I0[:3]

cur_I = I
for i in range(2):
    nxt_I = []
 for j in range(1, 3-i):
        r = resultant(cur_I[0], cur_I[j], a[i])
        nxt_I.append(r)
    cur_I = nxt_I

PR.<x> = Zp[]
f = cur_I[0](0, 0, x, 0, 0)
sol2 = f.roots()

sols = [set() for i in range(5)]
for a2, alpha2 in sol2:
    a0 = -Zp(88*a2 + 5*a2*a2 - 0x509A3978) / Zp(-5*a2)
    a1 = -Zp(17*a0 + 2*a0*a0 - 0x35368926) / Zp(13)
    a3 = -Zp(5*a2*a2 - 0x1EBFA92F) / Zp(232 - 4 * a2)
    g = 16*x*x + 8*x + -35*a3*a3 - 0x555CC98C
    sol4 = g.roots()
 for a4, alpha4 in sol4:
        a_ = [a0, a1, a2, a3, a4]
 if all (f(*a_) == 0 for f in I0):
 for i in range(5):
                sols[i].add(ZZ(a_[i]))

for i in range(5):
 for x_ in sols[i]:
        t = x_
 while True:
            msg = long_to_bytes(int(t))
 if all(32 < x < 128 for x in msg):
 print(f'Possible a{i}: {msg}')
            t += p
 if t > 2^32:
 break
```


## 输出

```
Possible a0: b'3cfb'
Possible a1: b'af5f'
Possible a2: b'9a18'
Possible a3: b'382a'
Possible a4: b'a23}'
```


## flag

`flag{3cfbaf5f9a18382aa23}`（注意 `}` 计入 20 字符内，flag 内容为 20 字符）。
