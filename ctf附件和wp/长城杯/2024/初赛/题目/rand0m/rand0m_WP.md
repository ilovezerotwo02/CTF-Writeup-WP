---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: rand0m
方向: 逆向
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://www.52pojie.cn/thread-1992448-1-1.html、https://xz.aliyun.com/news/16593、附件（题面下发为 pyd 模块）
抓取时间: 2026-12-13
完整度: 完整
---

# rand0m · 长城杯 2024 初赛

## 题面

> my random.

- 解出数：27
- 分值：218

## 附件

题面下发的是一个 Cython 编译的 Python 扩展模块（`.pyd`，文中称 `check.pyd` / `rand0m.pyd`）。本题在 `attachments/` 目录下**无独立附件归档**，模块随题目环境下发。

运行时需要 **Python 3.12.5** 环境（cython 版本相关的 ABI 绑定，版本不符会 ImportError）。

## 分析

### 摸清模块接口

```python
import rand0m
dir(rand0m)
```

暴露两个函数：

- `check(hex_str) -> bool`
- `rand0m(hex_str) -> tuple`

### 静态：常量都在 `off_18000B688`

`.pyd` 拖进 IDA（x64），模块常量集中在一张表里，由 `sub_180002BD0` 初始化（一路 `PyLong_FromLong` 往 `index 29..49` 里写）：

| index | 值 | 用途 |
| --- | --- | --- |
| 29 | 0 | — |
| 30 | 1 | — |
| 31 | 2 | — |
| 32 | 4 | `<<4` 的左移位数 |
| 33 | 5 | `>>5` 的右移位数 |
| 34 | 8 | — |
| 35 | 11 | `>>11` 的右移位数 |
| 36 | 16 | — |
| 37 | 23 | `>>23` 的右移位数 |
| 38 | 65537 | 幂指数（RSA 式） |
| 39 | 37360232 | — |
| 40 | 304643896 | — |
| 41 | 1244723021 | — |
| 42 | 2282784775 | — |
| 43 | 2563918650 | — |
| 44 | **2654435769** | XOR 常量（`0x9E3779B9`，Knuth 黄金比例常数） |
| 45 | 2918417411 | — |
| 46 | 3628702646 | — |
| 47 | 3773946743 | — |
| 48 | **4198170623** | AND 掩码 |
| 49 | **4294967293** | 取模（`0xFFFFFFFD`，即 2³²−3） |

### `sub_180001960` 是 `check`，`rand0m` 由它调用

关键指令序列（原文列出）：

- `PyNumber_Xor(v12, const[44])` —— 先与 `2654435769` 异或
- `sub_180004360(v6, const[35], 11, 1)` —— 自实现的右移 11 位
- `PyNumber_Power(..., const[38], ...)` —— 求 `65537` 次幂
- `PyNumber_Remainder(..., const[49])` —— 对 `4294967293` 取模

第二条支路：

- `sub_180004360(v12, const[33], 5, 0)` —— 右移 5
- 再 `const[37] = 23` 右移 —— 合起来是 `>>28`（等效）
- `PyNumber_Lshift(v12, const[32])` —— 左移 4
- `PyNumber_And(..., v16[48])` —— 与 `4198170623` 相与
- `PyNumber_Add` —— 两路相加

`sub_180004360` 是 cython 自己实现的右移（不是直接调 Python API），参数是 `(对象, 常量索引, 位数, 方向)`。

因此 `rand0m(n)` 的等价 Python：

```python
def rand0m(n):                      # n 是 hex 字符串
    n = int(n, 16)
    x = (((n ^ 2654435769) >> 11) ** 65537) % 4294967293
    y = ((n << 4) & 4198170623) + ((n >> 5) >> 23)
    return x, y
```

其中 `(n >> 5) >> 23` 即 `n >> 28`。

**注意坑**：cython 动态取常量时，32 位里只有 30 位有效，高位可能和静态值不一致 —— 这是另一篇题解（先知《cython逆向之CTF实战（1）》）专门提醒的。

### `check` 的逻辑

`check` 取输入**前 32 个字符**（即 16 字节 hex），每 8 个 hex 为一组调 `rand0m`，共 4 组，把 4 个 `(x, y)` 与内置的 4 组期望值比较。

**bug：不校验输入长度** —— 前 32 个 hex 对了就行，后面可以跟任意字符。这条在实战中意味着只要凑出 32 位 hex 即可。

### 动态：断点读期望值

静态读常量表比较累，动态更快：

1. 在 `rand0m` 里的 `PyNumber_Xor` 处下断，调 `rand0m.check("123456789abcdefedcba98765432123456789")`，断 4 次，读 PyLong 值分别是 `0x12345678`、`0x9ABCDEFE`、`0xDCBA9876`、`0x54321234` —— 印证了「每 8 个 hex 切一组」。
2. 在 `PyObject_RichCompare` 处下断。第一处比较需先把返回值改成 `Py_TrueStruct`（否则直接返回），到第二处比较时读 `rdx` 指向的 PyLong，得到 4 组期望值：

```
(0x98D24B3A, 0x12287F38)
(0xE0F1DB77, 0x4A30F74D)
(0xADF38403, 0x023A1268)
(0xD8499BB6, 0x88108807)
```

### 反解

两个返回值分别对应 `x` 与 `y`：

- `y` 好解：`y = ((n << 4) & 4198170623) + (n >> 28)`，写成 C 暴力遍历 `i` 从 0 到 `0xffffffff`：

  ```c
  for (unsigned long long i = 0; i <= 0xffffffffULL; i++)
      if ((((i << 4) & 4198170623ULL) + (i >> 28)) == y) printf("%08llX\n", i);
  ```

  因为 `n << 4 & mask` 只保留 `n` 的低 28 位信息，`n >> 28` 只保留高 4 位，映射基本上一一对应，单次遍历能筛出唯一解。
- `x` 好验证但不好反解（`65537` 次幂模 `4294967293`，`4294967293 = 0xFFFFFFFD` 是素数，理论上可求逆，但 `>>11` 丢信息）。实战做法：用 `y` 的解集作为候选，再用 `x` 的表达式逐个校验：

  ```python
  x = (((n ^ 2654435769) >> 11) ** 65537) % 4294967293
  ```

第一组候选（部分）为 `812287F3 812297F3 8122C7F3 ...`，其中命中 `813A97F3`。四组合成：

```
813A97F3 D4B34F74 802BA126 78950880
```

即 `813A97F3D4B34F74802BA12678950880`。

## 解题步骤

1. 准备 Python 3.12.5 环境，`import rand0m`，`dir(rand0m)` 确认暴露 `check` 与 `rand0m`。
2. `.pyd` 拖进 IDA，定位 `sub_180002BD0`（常量初始化）与 `off_18000B688`（常量表），抄出 29..49 号常量。
3. 读 `sub_180001960`（即 `check`），跟 `PyNumber_Xor` / `sub_180004360`（自实现右移）/ `PyNumber_Power` / `PyNumber_Remainder` / `PyNumber_Lshift` / `PyNumber_And` / `PyNumber_Add` 的调用顺序，还原 `rand0m` 表达式。
4. 在 `PyNumber_Xor` 下断，用已知输入确认「每 8 hex 一组、共 4 组」。
5. 在 `PyObject_RichCompare` 下断（第一处先改成 `Py_TrueStruct` 跳过），读 `rdx` 得 4 组期望 `(x, y)`。
6. 写 C 程序用 `y` 的表达式暴力筛候选（`0..0xffffffff`），再用 Python 的 `x` 表达式过滤，四组各得唯一解。
7. 拼接得 32 位 hex，套 `flag{...}`。

## Flag

```
flag{813A97F3D4B34F74802BA12678950880}
```

来源：52pojie xqyqx《2024长城杯初赛Reverse rand0m wp》 https://www.52pojie.cn/thread-1992448-1-1.html （2024-12-18），文中明确写出该 flag 并附运行截图。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- 52pojie xqyqx：https://www.52pojie.cn/thread-1992448-1-1.html
- 先知《cython逆向之CTF实战（1）》：https://xz.aliyun.com/news/16593
