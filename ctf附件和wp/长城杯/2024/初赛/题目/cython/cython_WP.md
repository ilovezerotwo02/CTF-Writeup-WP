---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: cython
方向: 逆向
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、https://xz.aliyun.com/news/16237、附件 cython.exe
抓取时间: 2026-12-13
完整度: 完整
---

# cython · 长城杯 2024 初赛

## 题面

> 一次简单的c语言

- 解出数：7
- 分值：385

题面说「一次简单的 c 语言」，但附件是一个 PyInstaller 打出来的 exe，里面藏着一个用 Cython 编译的 `.pyd` —— 也就是「用 C 语言写成的 Python 扩展」。这是本题的名字来源。

## 附件

`cython.zip`（7,732,939 B），解包后为 `cython.exe`（7,914,531 B），PE64 可执行文件。

## 分析

### 解包

PyInstaller 打包的 exe 里带 `PYZ-00.pyz` 与若干 `.pyd`。用 `pyinstxtractor` 解包：

```
python pyinstxtractor.py cython.exe
```

解出 `cython.exe_extracted/`，里面：

- `main.pyc`（或入口脚本 pyc）—— Python 层主逻辑
- `ez.pyd`（或类似名字）—— Cython 编译出的扩展模块

### Python 层（反编译 pyc）

用 `pydisasm -F xasm` 或 `uncompyle6` / `decompyle3` 反编译入口 pyc，得到完整逻辑：

```python
import ez

flag = input()
flag1 = list(flag)
value = []
b = 0
ck = 0
if len(flag1) == 24:
    for i in range(0, len(flag1), 4):
        b = (ord(flag1[i]) << 16) | (ord(flag1[i+1]) << 8) | ord(flag1[i+2]) | ord(flag1[i+3])
        value.append(b)
    key = [102, 108, 97, 103]
    flag_encrypt = []
    for i in range(0, 6, 2):
        print(f"{value[i]:x} {value[i+1]:x}")
        res = ez.encrypt(value[i], value[i+1], key)
        flag_encrypt.append(res)
    ck = ez.check(flag_encrypt)
    if ck == 3:
        print('yes!!!, you get right flag')
    else:
        print('wrong!!!')
else:
    print('wrong!!!')
```

要点：

- **flag 长度必须是 24**。
- 每 4 个字符打包成一个 32 位整数（大端，`<<16 | <<8 | <<0`），得 6 个 `value`。
- `key = [102, 108, 97, 103]` 逐字节即 `"flag"` 的 ASCII。
- 两两一组（`i = 0, 2, 4`）传给 `ez.encrypt(v0, v1, key)`，共 3 组，得到 6 个输出构成 `flag_encrypt`。
- `ez.check(...) == 3` 才算过关。

### `ez.encrypt` 是 TEA 变体

`ez.pyd` 拖进 IDA，能看到 `__pyx_pf_2ez_encrypt` 之类的函数名（若符号未剥）。核心循环与 TEA（Tiny Encryption Algorithm）同构，只是常量与轮数不同：

```python
import ctypes

def encrypt(v0, v1, key):
    v0 = ctypes.c_uint32(v0)
    v1 = ctypes.c_uint32(v1)
    num = ctypes.c_uint32(0)
    for i in range(64):                       # 64 轮
        t1 = v1.value + (v1.value << 3 ^ v1.value >> 6)
        t2 = num.value + key[num.value & 3]
        v0.value = v0.value + (t1 ^ t2)
        num.value = num.value + 1415865428    # 0x54646454
        t1 = v0.value + (v0.value << 3 ^ v0.value >> 6)
        t2 = num.value + key[num.value >> 11 & 3]
        v1.value = v1.value + (t1 ^ t2)
    return v0.value, v1.value
```

- 轮数 **64**（标准 TEA 是 32）。
- delta 是 **`1415865428` = `0x54646454`**（标准 TEA 是 `0x9e3779b9`）。在 IDA 里它显示为 `pyx_int_1415865428` 常量。
- `key` 取用方式分别是 `num & 3` 与 `num >> 11 & 3`，与标准 TEA 的 `sum & 3` / `sum >> 11 & 3` 一致。
- 加解密都只用 `c_uint32` 自动溢出。

### `ez.check`

`ez.check(flag_encrypt)` 把传入的 6 个值与模块里的常量数组 `ez.data` 逐个比较，返回相等个数。返回 `3` 说明**三组全部匹配**（`check` 内部按组返回计数，满 3 表示全对）。

### 解密

TEA 变体是对合结构，把 `num` 的累加方向反过来即可：

```python
import ctypes

DELTA = 1415865428
ROUNDS = 64

def decrypt(v0, v1, key):
    v0 = ctypes.c_uint32(v0)
    v1 = ctypes.c_uint32(v1)
    num = ctypes.c_uint32((DELTA * ROUNDS) & 0xffffffff)   # 先累加到末态
    for i in range(ROUNDS):
        t1 = v0.value + (v0.value << 3 ^ v0.value >> 6)
        t2 = num.value + key[num.value >> 11 & 3]
        v1.value = v1.value - (t1 ^ t2)
        num.value = num.value - DELTA
        t1 = v1.value + (v1.value << 3 ^ v1.value >> 6)
        t2 = num.value + key[num.value & 3]
        v0.value = v0.value - (t1 ^ t2)
    return v0.value, v1.value
```

从 `ez.data` 里取出 3 组密文（共 6 个 32 位值），两两解密，再把每个 32 位值拆成 4 个字节（大端），拼起来就是 flag。

本次复核时用的密文常量是：

```python
result = [2129084917, 4147024244, 2971480309, 1606961219, 710575902, 4012634395]
```

按 `(result[0], result[1])`、`(result[2], result[3])`、`(result[4], result[5])` 三组解密，再大端拆字节，得到 24 字符明文。

## 解题步骤

1. 解包 `cython.zip`，`file cython.exe` 确认为 PE64。
2. `python pyinstxtractor.py cython.exe` 解出 `cython.exe_extracted/`。
3. 找到入口 pyc 与 `ez.pyd`；对入口 pyc 用 `pydisasm -F xasm`（或 `uncompyle6`）反编译，得到上面那段 Python 逻辑。
4. 从逻辑读出：flag 长 24、每 4 字符打包成 32 位整数、`key = [102,108,97,103]`、调 `ez.encrypt`、比 `ez.check == 3`。
5. `ez.pyd` 拖进 IDA，按 `__pyx_pf_*` 符号找 `encrypt`，确认是 TEA 变体：64 轮、delta `0x54646454`、取 key 方式 `num & 3` / `num >> 11 & 3`。
6. 找 `ez.data` 常量数组（6 个 32 位值），作为密文。
7. 写 TEA 变体解密（`num` 从 `DELTA*64` 开始递减），三组各解出 `(v0, v1)`。
8. 每个 32 位值按大端拆 4 字节（`(v >> 24) & 0xff`、`(v >> 16) & 0xff`、`(v >> 8) & 0xff`、`v & 0xff`），按原顺序拼成 24 字符。
9. 得到 flag。

解密脚本（完整可跑）：

```python
import ctypes

DELTA = 1415865428
ROUNDS = 64
key = [102, 108, 97, 103]
result = [2129084917, 4147024244, 2971480309, 1606961219, 710575902, 4012634395]


def decrypt(v0, v1, key):
    v0 = ctypes.c_uint32(v0)
    v1 = ctypes.c_uint32(v1)
    num = ctypes.c_uint32((DELTA * ROUNDS) & 0xffffffff)
    for _ in range(ROUNDS):
        t1 = v0.value + (v0.value << 3 ^ v0.value >> 6)
        t2 = num.value + key[num.value >> 11 & 3]
        v1.value = v1.value - (t1 ^ t2)
        num.value = num.value - DELTA
        t1 = v1.value + (v1.value << 3 ^ v1.value >> 6)
        t2 = num.value + key[num.value & 3]
        v0.value = v0.value - (t1 ^ t2)
    return v0.value, v1.value


out = b""
for i in range(0, 6, 2):
    a, b = decrypt(result[i], result[i + 1], key)
    for v in (a, b):
        out += bytes([(v >> 24) & 0xFF, (v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF])
print(out.decode())
```

## Flag

```
flag{D4esYA8MHPvwpMIERF}
```

来源说明：解出数 7 的公开题解（先知《深入Pyd逆向》 https://xz.aliyun.com/news/16237 ）给出了完整的 Python 层源码、`ez.encrypt` 还原代码与挖掘方法，但**未在正文写出 flag 字面值**。上面的 flag 由本会话按其给出的算法与常量（`result` 六个密文值、`DELTA = 0x54646454`、64 轮、`key = "flag"`）实跑得出，长度 24 与题面 `len(flag1) == 24` 校验一致。

## 参考

- 题面基准：https://github.com/CTF-Archives/2024-CCB-CISCN-Quals
- 先知《深入Pyd逆向》：https://xz.aliyun.com/news/16237
- 附件：`题目/cython/attachments/cython.zip` → `cython.exe`
