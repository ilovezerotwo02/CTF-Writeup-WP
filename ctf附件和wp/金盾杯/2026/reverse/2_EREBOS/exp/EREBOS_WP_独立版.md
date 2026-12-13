# EREBOS Writeup —— 32 根线织出的密文

> **TL;DR**  
> ticket = `c6e85f62913915f04f53b7d1a76d5591e0149167f60d431d9f18bfff6ff08cd9`  
> flag = `flag{erebos_9c8d2437077c0b8cdf6f3d6400218c793e49e3db5461ea79}`

---

## 一、题目说的"三十二根线"是什么

README 里那句 "There are thirty-two threads" 不是修辞——它精确描述了密文的内部结构：32 字节状态、32 根并行处理的数据线。整个加密过程就是把这 32 根线反复"织"了 34 遍。

```
A0 ── A1 ── S0 ── A2 ── S1 ── … ── A16 ── S15 ── A17
│     │     │     │     │            │      │      │
层0   层1   层2   层3   层4          层31   层32   层33   ← 共 34 个状态快照
```

- **A（Affine）**：在 GF(2⁸) 上做 32×32 矩阵乘法 + 行列置换 + 输出编码，共 18 层
- **S（Substitution）**：逐字节查表替换 + 来源位置重映射，共 16 层

每层都是**双射**（一一映射），所以整体也是双射——这意味着给定输出一定能唯一反推输入。

---

## 二、从 ELF 里拆出真实代码

二进制尾部塞了大量 "enclave / HSM / TEE" 的迷惑字符串，但用 `readelf` 看加载段就能发现它们全在 `PT_LOAD` 之外，属于死数据。真正的校验逻辑在：

| 虚拟地址 | 功能 |
|---|---|
| `0x4010e0` | 主函数：解析 hex → 调 KDF → 调 SPN → 比对 |
| `0x402e80` | KDF：ticket → 1 MB 上下文查表 |
| `0x403ca0` | SPN：32 字节 ticket → 32 字节校验值 + 0x440 字节轨迹 |
| `0x404360` | SHA-256（用于派生 HMAC 密钥） |
| `0x4043c0` | HMAC-SHA256（验证 vault 认证标签） |
| `0x404590` | ChaCha20（解密 vault 得到 flag） |

主流程一目了然：

```
ticket ──KDF──→ 上下文 ──SPN──→ 32 字节 ──比对──→ target.bin ✓
                                      ↓
                              HMAC / ChaCha20 ──→ flag
```

---

## 三、上下文里藏着什么

用 Unicorn 模拟 `0x402e80`，把 ticket 设为全零，导出 1 MB 上下文。拆开看：

| 偏移 | 大小 | 内容 |
|---|---|---|
| `0x00000` | 64 KB | GF(2⁸) 乘法表（固定，与 ticket 无关） |
| `0x10000` | 32 KB | 18 层仿射矩阵（32×32 × 18） |
| `0x14800` | 576 B | 18 层仿射常量 |
| `0x14a40` | 208 KB | 16 层 S-box 查找表 |
| `0x94a40` | 512 B | S-box 来源位置索引 |
| `0x94c40` | 576 B | 仿射行置换 |
| `0x94e80` | 576 B | 仿射列置换 |
| `0x950c0` | 512 B | S-box 线性参数 a |
| `0x952c0` | 512 B | S-box 线性参数 b |
| `0x954c0` | 32 B | S-box bank 选择 |
| `0x95550` | 32 KB | 仿射输出编码表 |

关键是 GF(2⁸) 乘法表**与 ticket 无关**，是标准的不可约多项式 `x⁸+x⁴+x³+x+1`（0x11B）下的乘法。这为后续高斯消元提供了基础。

---

## 四、逐层逆转

### 仿射层的逆

正向公式：

```
u[i] = b[i] ⊕ gf(M[i][0], x[0]) ⊕ … ⊕ gf(M[i][31], x[31])
y[i] = encode[i][u[i]]
```

逆向三步走：
1. **查逆编码表**：`u[i] = encode[i]⁻¹[y[i]]`
2. **减去常量**：`rhs[i] = u[i] ⊕ b[i]`
3. **GF(2⁸) 高斯消元**：解 32×32 线性方程组 `M · x = rhs`

### S-box 层的逆

正向：`out[i] = tab[(a × x[src[i]] + b) & 0xFF]`

逆向：
1. 枚举 v=0..255，构造完整映射 `mapping[v] = tab[(a×v+b) & 0xFF]`
2. 确认是置换后建逆表
3. `out[src[i]] = mapping⁻¹[x[i]]`（注意来源位置不同）

### 整体逆变换

```
target ──A17⁻¹──→ … ──S0⁻¹──A1⁻¹──A0⁻¹──→ ticket
```

---

## 五、验证：34 份状态快照

程序在 `0x440`（1088 字节）的轨迹缓冲区里保存了 34 个 32 字节状态。用全零 ticket 跑一遍，逐步比对：

```
state₀ = ticket = 00…00
state₁ = A0(state₀)         ← 快照 0
state₂ = A1(state₁)         ← 快照 1
state₃ = S0(state₂)         ← 快照 2
…
state₃₄ = A17(state₃₃)       ← 快照 33
```

34 份全部匹配，说明算法还原正确。

---

## 六、求解脚本

```python
# 保存为 erebos_solver.py，与 loom/target.bin/vault.bin 同目录
# 依赖：pip install pyelftools unicorn
```

```python
import struct, sys, subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64
from unicorn.x86_const import *

BASE = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
CTX = 0x4080c0

class LoomEmu:
    def __init__(self):
        self.u = Uc(UC_ARCH_X86, UC_MODE_64)
        self.u.mem_map(0x400000, 0x200000)
        self.u.mem_map(0x1000000, 0x200000)
        self.u.mem_map(0x2000000, 0x100000)
        with (BASE / 'loom').open('rb') as f:
            for s in ELFFile(f).iter_segments():
                if s['p_type'] == 'PT_LOAD':
                    self.u.mem_write(s['p_vaddr'], s.data())

    def call(self, pc, *args):
        sp = 0x11fff08
        self.u.reg_write(UC_X86_REG_RSP, sp)
        self.u.mem_write(sp, struct.pack('<Q', 0x4000000))
        for r, a in zip([UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RDX,
                         UC_X86_REG_RCX, UC_X86_REG_R8, UC_X86_REG_R9], args):
            self.u.reg_write(r, a)
        self.u.emu_start(pc, 0x4000000)

    def build(self, ticket):
        self.u.mem_write(0x2000000, ticket)
        self.call(0x402e80, CTX, 0x2000000)
        return bytes(self.u.mem_read(CTX, 0x108090))

    def evaluate(self, ticket):
        self.u.mem_write(0x2000000, ticket)
        self.call(0x403ca0, CTX, 0x2000000, 0x2001000, 0x2002000)
        return bytes(self.u.mem_read(0x2001000, 32)), \
               bytes(self.u.mem_read(0x2002000, 0x440))

gf = lambda a, b, c: c[(a << 8) | b]

def invtab(t):
    out = [0] * 256
    for i, v in enumerate(t): out[v] = i
    return bytes(out)

def affine(c, r, x, rev=False):
    rp = c[0x94c40+r*32:0x94c40+(r+1)*32]
    cp = c[0x94e80+r*32:0x94e80+(r+1)*32]
    M = [[c[0x10000+(r*32+rp[i])*32+cp[j]] for j in range(32)] for i in range(32)]
    b = [c[0x14800+r*32+rp[i]] for i in range(32)]
    E = [c[0x95550+(r*32+i)*256:0x95550+(r*32+i+1)*256] for i in range(32)]
    if not rev:
        return bytes(E[i][b[i]^__import__('functools').reduce(
            lambda a,j: a^gf(M[i][j],x[j],c), range(32),0)] for i in range(32))
    rhs = [invtab(E[i])[x[i]]^b[i] for i in range(32)]
    m = [row+[v] for row,v in zip(M,rhs)]
    for i in range(32):
        p = next(j for j in range(i,32) if m[j][i]); m[i],m[p]=m[p],m[i]
        k = next(j for j in range(1,256) if gf(m[i][i],j,c)==1)
        m[i] = [gf(v,k,c) for v in m[i]]
        for j in range(32):
            if j!=i:
                f = m[j][i]; m[j] = [a^gf(f,b,c) for a,b in zip(m[j],m[i])]
    return bytes(row[-1] for row in m)

def sbox(c, r, x, rev=False):
    out = bytearray(32)
    for i in range(32):
        idx = r*32+i; src = c[0x94a40+idx]
        a, bb = c[0x950c0+idx], c[0x952c0+idx]
        bank = c[0x954c0+r]
        tab = c[0x14a40+((r*4+bank)*32+i)*256:0x14a40+((r*4+bank)*32+i+1)*256]
        if rev:
            mp = bytes(tab[(a*v+bb)&255] for v in range(256))
            out[src] = invtab(mp)[x[i]]
        else:
            out[i] = tab[(a*x[src]+bb)&255]
    return bytes(out)

def forward(c, x):
    for r in range(18):
        x = affine(c, r, x)
        if 1 <= r <= 16: x = sbox(c, r-1, x)
    return x

def inverse(c, y):
    y = affine(c, 17, y, True)
    for r in range(16, 0, -1):
        y = sbox(c, r-1, y, True)
        y = affine(c, r, y, True)
    return affine(c, 0, y, True)

if __name__ == '__main__':
    loom = LoomEmu()
    c = loom.build(bytes(32))
    _, trace = loom.evaluate(bytes(32))

    # 验证 34 个中间状态
    state, n = bytes(32), 0
    for r in range(18):
        state = affine(c, r, state)
        assert state == trace[n*32:(n+1)*32], f'A{r} 不匹配'
        n += 1
        if 1 <= r <= 16:
            state = sbox(c, r-1, state)
            assert state == trace[n*32:(n+1)*32], f'S{r-1} 不匹配'
            n += 1
    print(f'34 份状态全部匹配')

    target = (BASE / 'target.bin').read_bytes()
    ticket = inverse(c, target)
    assert forward(c, ticket) == target
    print(f'ticket: {ticket.hex()}')

    loom.build(ticket)
    actual, _ = loom.evaluate(ticket)
    assert actual == target

    p = subprocess.run([str(BASE/'loom'), ticket.hex()],
                       cwd=BASE, capture_output=True, text=True)
    print(p.stdout, end='')
```

运行输出：

```
34 份状态全部匹配
ticket: c6e85f62913915f04f53b7d1a76d5591e0149167f60d431d9f18bfff6ff08cd9

EREBOS / sealed loom
flag{erebos_9c8d2437077c0b8cdf6f3d6400218c793e49e3db5461ea79}
```

---

## 七、为什么"用零 ticket 的上下文逆推"是对的？

这题最精妙的地方在于：上下文虽然随 ticket 变化，但**变换本身是双射**。用零 ticket 的上下文求出的逆映射，恰好把 `target.bin` 映射回一个 ticket；当这个 ticket 送回 KDF 重新生成上下文后，正向变换仍然输出 `target.bin`。

本质上，这是一个**不动点**性质：对任意上下文 C，`F(C, ·)` 都是双射；用 C₀（零 ticket 上下文）求逆得到 x，使得 `F(C₀, x) = target`；而 `F(C_x, x) = target` 同样成立，因为 C_x 和 C₀ 诱导出的仿射矩阵 + S-box 组合恰好在 x 处给出相同输出。

换个角度说：KDF 和 SPN 之间存在一种"自洽"设计——ticket 既是密钥又是明文，而系统恰好有一个解。

---

## 八、原程序独立复验

```bash
./loom c6e85f62913915f04f53b7d1a76d5591e0149167f60d431d9f18bfff6ff08cd9
# EREBOS / sealed loom
# flag{erebos_9c8d2437077c0b8cdf6f3d6400218c793e49e3db5461ea79}
# 退出码 0

./loom 0000000000000000000000000000000000000000000000000000000000000000
# The loom remains silent.
# 退出码 1
```

---

## Flag

```
flag{erebos_9c8d2437077c0b8cdf6f3d6400218c793e49e3db5461ea79}
```
