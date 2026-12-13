---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: EzFlag
方向: 密码学
来源: luoy.ing（落樱） https://luoy.ing/posts/ciscn-s19-quals-writeup/；blog.moling.ink（墨凌） https://blog.moling.ink/articles/2025-ccb-ciscn/；moyuin.top https://moyuin.top/blog/；cnblogs / Havoc https://www.cnblogs.com/Havoc/articles/19422254；蚁景网安实验室 https://www.yijinglab.com/specialized/20260116083502
抓取时间: 2026-12-13
完整度: 完整
---

# EzFlag 密码学 Writeup

## 题面

> 这是一个简单的逆向，轻轻松松获取flag

## 公开题解

### 来源：luoy.ing（落樱）

> 原文：https://luoy.ing/posts/ciscn-s19-quals-writeup/

## [密码学] EzFlag

丢进 IDA。Flag 是由一个长得像 RNG 的东西生成的：

![Screenshot-20251228165547](https://luoy.ing/assets/DOolUbtp_Z10zLB5.webp)

还有个表：

![Screenshot-20251228165606](https://luoy.ing/assets/DFXSz2fZ_Z9u6CK.webp)

不难猜测到这个东西是循环的，所以实际不用算那么多次：

```
def f(a1: int) -> int:
    a1 = a1
    v5 = 0
    v4 = 1
    for i in range(a1 % 24):
        v2 = v4
        v4 = (v5 + v4) & 0xF
        v5 = v2
    return "012ab9c3478d56ef"[v5]

for i in range(128):
    print(f(i), end='')
print()

v11 = 1
print("flag{", end='')
for i in range(32):
    print(f(v11), end='')
    if i == 7 or i == 12 or i == 17 or i == 22:
        print('-', end='')
    v11 *= 8
    v11 += i + 64
    v11 %= (1 << 64)
print('}')

# flag{10632674-1d219-09f29-14769-f60219a24}
```

### 来源：blog.moling.ink（墨凌）

> 原文：https://blog.moling.ink/articles/2025-ccb-ciscn/

### EzFlag

使用IDA 伪代码分析main 函数得出固定密码 `V3ryStr0ngp@ssw0rd`；else 块中 for 循环用于计算flag内容；每次循环后有sleep拖延运行时长；v11的数值在多次循环后会变成极大数

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_02.png)

用 Python 复现函数 f() 发现计算结果每24个为一个循环，因此传入 f() 函数的 v11 可以通过取模24的方式减小计算量

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_03.png)

使用IDA编辑代码，jmp跳过密码验证环节空出代码位置

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_04.png)

重新组织字节码结构

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_05.png)

在 f() 函数调用前对参数进行取模

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_06.png)

删除sleep代码

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_07.png)

应用编辑后运行

![image](https://blog.moling.ink/articles/2025-ccb-ciscn/2025-ccb-ciscn_08.png)

 ```python # f() 函数验证脚本  a1 = 100 v5 = 0 v4 = 1 for i in range(a1):     v2 = v4     v4 = (v5 + v4) & 0xF     v5 = v2     print(v5, end=' ') ``` |

### 来源：moyuin.top

> 原文：https://moyuin.top/blog/

### EzFlag

先识别目标：

- `file EzFlag` → `ELF 64-bit LSB pie executable, x86-64`
  这说明它是 Linux ELF，可在做静态分析（strings/objdump），但直接运行需要 Linux 环境。
  反编译查看字符串数据得到：
- 输入提示：`Enter password:`
- 硬编码口令：`V3ryStr0ngp@ssw0rd`
- flag 前缀：`flag{`
- 看起来像十六进制表的串：`012ab9c3478d56ef`

符号表里能直接看到 `main`，并且二进制未 stripped（可直接按符号反汇编）。
`main` 的关键流程：

1. 打印 `Enter password:` 并读入一行字符串。
2. 将输入与常量口令做比较；不一致则打印 `Wrong password!` 并退出。
3. 一致则进入循环打印 flag 内容：

- 循环 32 次，每次调用一个函数 `f(unsigned long long)` 生成一个索引
- 用该索引从全局字符串 `K` 中取一个字符并输出
- 在 `i == 7, 12, 17, 22` 时额外输出 `-`

因此最终输出形状不是标准 UUID 的 8-4-4-4-12，而是程序硬编码的插入位置：8-5-5-5-9。

因此可以根据逻辑写出 flag 还原代码：

```
#!/usr/bin/env python3
"""Solve script for EzFlag.

Reconstructs the exact flag string printed by the ELF binary.
"""


def solve() -> str:
    # Extracted from .bss global std::string K initialization
    # (see objdump disasm of __static_initialization_and_destruction_0)
    K = "012ab9c3478d56ef"

    # Fibonacci mod 16 has Pisano period 24 (true for 2^k with k>=3: 3*2^(k-1)).
    # The binary's f(n) returns F(n) mod 16 (F(0)=0, F(1)=1), used as index into K.
    F = [0] * 24
    F[0] = 0
    F[1] = 1
    for i in range(2, 24):
        F[i] = (F[i - 1] + F[i - 2]) & 0xF

    # The program uses an unsigned long long seed that grows rapidly.
    # We only need seed modulo 24 due to the Pisano period.
    seed_mod24 = 1 % 24

    out_chars: list[str] = []
    for i in range(32):
        idx = F[seed_mod24]
        out_chars.append(K[idx])

        # In main, it prints '-' after i == 7, 12, 17, 22 (0-based).
        if i in (7, 12, 17, 22):
            out_chars.append("-")

        # seed = (seed << 3) + (i + 0x40)
        seed_mod24 = (seed_mod24 * 8 + (i + 0x40)) % 24

    return "flag{" + "".join(out_chars) + "}"


def main() -> None:
    print(solve())


if __name__ == "__main__":
    main()
```

`flag{10632674-1d219-09f29-147a2-760632674}`

### 来源：cnblogs / Havoc

> 原文：https://www.cnblogs.com/Havoc/articles/19422254

## *EZFlag*

> 这是一个简单的逆向，轻轻松松获取flag

将附件拖进`IDA`看一下
找到`main`函数,分析一下逻辑
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260104195721179-1821363799.png)
**逻辑分析：**

| 组件 | 作用 |
| --- | --- |
| 密码验证 | 严格匹配 "V3ryStr0ngp@ssw0rd"，否则退出。 |
| 正确后逻辑 | 生成 32 个数字字符（0-9），每8个字符插入`-` |
| v11 作用 | 递推变量，通过公式`v11 = v11*8 + i + 64`更新，作为 f() 的输入。 |
| f(v11) | 未实现，但必须返回 0-9 的整数值（确保输出单数字字符）。 |
| 输出内容 | 整数的十进制字符串表示（如 f(v11)=5 → 输出 "5"，不是字符 '5'）。 |

据此我们还需要知道`f()`函数的逻辑
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260104195803831-1714737326.png)
**逻辑分析：**

| 组件 | 说明 |
| --- | --- |
| 斐波那契模 16 | 计算 F\_{i\_1} mod 16（F0=0, F1=1, F2=1, F3=2, ...），结果在 0-15 范围内。 |
| K 字符串 | xxxxxxxxxxxxxxxx（16 个字符，索引 0-15 对应字符 '0'-'F'）。 |
| 返回值 | 字符的 ASCII 码（例如 K[0] = '0' → 返回 48，K[1] = '1' → 返回 49）。 |
| 输出行为 | 由于返回的是 ASCII 码值，main 函数会将其作为整数输出（如 48 → 输出字符串 "48"）。 |

分析到这里，我们还需要找到`K`的字符串，通过`Shift+F12`发现可以字符串`012ab9c3478d56ef`
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260104200737930-894081248.png)
发现这就是`K`值
编写解密脚本

```
K = "012ab9c3478d56ef"

# 预计算斐波那契模16的24项周期序列
fib_mod16 = []
a, b = 0, 1
for _ in range(24):
    fib_mod16.append(a)
    a, b = b, (a + b) % 16  #模16确保数值在0-15范围内

v11 = 1
flag_chars = []

for i in range(32):
    #使用当前v11计算索引
    idx = v11 % 24

    #获取斐波那契模16的值（用于K字符串索引）
    fib_val = fib_mod16[idx]

    #从K字符串获取字符
    char = K[fib_val]
    flag_chars.append(char)

    # 在指定位置插入分隔符（i=7,12,17,22对应第8/13/18/23个字符）
    if i in [7, 12, 17, 22]:
        flag_chars.append('-')

    # 更新v11（v11 = v11 * 8 + i + 64）
    v11 = (v11 * 8) + i + 64

    # 模拟C++ 64位无符号整数溢出
    # 0xFFFFFFFFFFFFFFFF = 64个1，相当于64位掩码
    v11 = v11 & 0xFFFFFFFFFFFFFFFF

print("flag{" + "".join(flag_chars) + "}")

#flag{10632674-1d219-09f29-14769-f60219a24}
```

### 来源：蚁景网安实验室

> 原文：https://www.yijinglab.com/specialized/20260116083502

## 2.2 Ezflag

先ida进行一个逆向找到main函数

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/18e82cf1-4331-431d-891c-c5230a873858.png)

只有当输入的密码完全等于 **V3ryStr0ngp@ssw0rd** 时，程序才会进入 else 分支生成 Flag

```
std::operator<<<std::char_traits<char>>(&_bss_start, "flag{");v11 = 1LL; // 初始状态设为 1
```

程序先打印 flag{，v11 被初始化为 1

```
for ( i = 0; i <= 31; ++i ) {    v9 = f(v11); // 调用关键函数 f，基于当前状态 v11 计算出一个字符    std::operator<<<...>((unsigned int)v9); // 打印该字符        // 格式化控制：插入连字符    if ( i == 7 || i == 12 || i == 17 || i == 22 ) {        std::operator<<<...("-");    }​    // 状态更新公式 (核心数学逻辑)    v11 *= 8LL;    v11 += i + 64;​    // 延时处理    v8 = 1;    std::this_thread::sleep_for(...); // 每秒打印一个字符，增加仪式感}
```

程序运行一个 for 循环，从 i = 0 到 31，总共生成 **32 个字符**

而我们也可以推导一下v11的状态

- **初始值**：`v11_0 = 1`
- **第一次迭代后**：`v11_1 = 1 * 8 + (0 + 64) = 72`
- **第二次迭代后**：`v11_2 = 72 * 8 + (1 + 64) = 649`
- **第三次迭代后**：`v11_3 = 649 * 8 + (2 + 64) = 5256`

通过数学归纳法，可以得出v11的通项公式：

```
v11_k = 8^k * 1 + Σ(i=0到k-1) (i + 64) * 8^(k-1-i)
```

归纳化简之后就是

```
v11_k = 8^k + Σ(j=0到k-1) (64 + j) * 8^(k-1-j)
```

其中j = k-1-i，这个公式展示了v11的指数级增长特性。随着k的增大，v11的值会变得极其庞大：

- k = 8时：`v11_8 ≈ 2.68 × 10^8`
- k = 16时：`v11_16 ≈ 7.2 × 10^16`
- k = 32时：`v11_32 ≈ 2.81 × 10^29`

这种指数级增长意味着v11的范围从1变化到约2^97

f函数

```
__int64 f(unsigned __int64 n) {       v5 = 0; v4 = 1;        for (i = 0; i < n; ++i) {                v2 = v4;                v4 = (v5 + v4) & 0xF;  // mod 16                v5 = v2;    }        return K[v5];}
```

这明显就是斐波那契数列取模运算

函数f的输入是v11 mod 16的值，记为n，函数f计算斐波那契数列的第n项F(n)，然后对16取模，最后查表返回K[F(n) mod 16]

通过计算，前8个斐波那契数列值及其模16结果：

- F(0) = 0 → 0 mod 16 = 0
- F(1) = 1 → 1 mod 16 = 1
- F(2) = 1 → 1 mod 16 = 1
- F(3) = 2 → 2 mod 16 = 2
- F(4) = 3 → 3 mod 16 = 3
- F(5) = 5 → 5 mod 16 = 5
- F(6) = 8 → 8 mod 16 = 8
- F(7) = 13 → 13 mod 16 = 13
- F(8) = 21 → 21 mod 16 = 5

对于n=9及更大的值，斐波那契数列的模16结果呈现周期性，周期为24 这是因为斐波那契数列模m的周期，在m=16时为24

将v11 mod 16的周期规律与f函数的映射结合，得到最终的字符序列：

根据14周期规律，v11 mod 16的序列为[8, 1, 2, 3, 4, 9, 6, 7, 8, 1, 2, 3, 4, 9, 6, 7, 8, 1, 2, 3, 4, 9, 6, 7, 8, 1, 2, 3, 4, 9, 6, 7]

将每个值输入f函数：

- f(8) → K[5]
- f(1) → K[1]
- f(2) → K[1]
- f(3) → K[2]
- f(4) → K[3]
- f(9) → K[2]
- f(6) → K[8]
- f(7) → K[13]

以此类推，应用完整的14周期规律

全局字符表 K = "012ab9c3478d56ef"

```
def get_period():    v5 = 0    v4 = 1    seq = [0]        # Pisano period for 16 is 24.    for _ in range(100):         v2 = v4        v4 = (v5 + v4) & 0xF        v5 = v2        seq.append(v5)            return 24, seq​def solve():    period, sequence = get_period()        K = "012ab9c3478d56ef"        v11 = 1    flag = ""        print("flag{", end="")        for i in range(32):        # f(v11) returns K[sequence[v11 % period]]        idx = sequence[v11 % period]        c = K[idx]                print(c, end="")        flag += c                if i in [7, 12, 17, 22]:            print("-", end="")            flag += "-"                    v11 = v11 * 8 + i + 64        v11 &= 0xFFFFFFFFFFFFFFFF # Mask to 64 bits to simulate overflow            print("}")​if __name__ == "__main__":    solve()
```

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/e8ccc1f3-90a5-4c57-b9ae-7ff87af2924a.png)

