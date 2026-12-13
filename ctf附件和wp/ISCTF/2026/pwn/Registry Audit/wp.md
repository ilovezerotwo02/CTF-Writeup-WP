# ISCTF 2026 — Pwn「Registry Audit」Writeup

## Flag

```
ISCTF{n0_sh3ll_0nly_th3_p4per_tr41l}
```

✅ 本题**无需容器**，纯离线从 `chal` + `sealed.rec` 反推得出。已用 gdb 直接调用 `stamp_record` 验证。

## 一、题目背景

> 登记处把这套工具下线了，但保留了当年审计员用的那个构建。
> 它仍然保留着自己的记录，以及随它一起发出去的那份封存文件。

附件：

- `chal` — 静态链接、无 PIE、未 strip 的 ELF64（876 KB）
- `sealed.rec` — 18 字节：`7806 31e6 c579 e09e 9008 1f15 6381 e841 c01c`

`chal` 是个菜单程序：

```
1 list  2 edit  3 view  4 audit  0 exit
```

对应四个函数：

| 菜单 | 函数 | 地址 |
|---|---|---|
| 1 list | `walk_records` | 0x401cba |
| 2 edit | `set_record` | 0x401d10 |
| 3 view | `show_record` | 0x401dbf |
| 4 audit | `check_seal` | 0x401e0f |

## 二、全局数据结构

| 符号 | 地址 | 说明 |
|---|---|---|
| `g_book` | 0x4bfaa0 | 记录本；`record[i]` 起始 = `g_book + (i+1)*0x40` |
| `g_book+0x3c` | 0x4bfadc | **记录长度字段**，main 里初始化为 `0x40` |
| `g_state` | 0x4bfe00 | 8 个 dword，由 `load_index()` 派生 |
| `g_runs` | 0x4bfe20 | stamp 计数器 |
| `g_maint` | 0x4bfde0 | maintenance 标志 |

常量表（`.rodata`）：

| 符号 | 地址 | 长度 |
|---|---|---|
| `g_tab_a` | 0x491020 | 32 B |
| `g_tab_b` | 0x491040 | 32 B |
| `g_tab_c` | 0x491060 | 18 B |
| `g_tab_d` | 0x491080 | 36 B |
| `g_tab_e` | 0x4910b0 | 18 B |

```
g_tab_a = 511f9c3d 02e74a86 bd31705c 28af46e9 930c67d2 3b84f01a c5782e06 9b4de357
g_tab_b = 2c910ed7 48b3156a f2398503 be57c821 7de61b94 40af0ad3 68358c12 f95eb127
g_tab_c = aa139cc3 7e7a6b71 9ad1e324 780b6134 7f5e
g_tab_d = 00000000 00001a43 6e010d5f 1f03316f 19580a00 06595437 046b0051 06372b08 4e4b1600
g_tab_e = 00000000 00001e51 6b173741 5c186b44 5d11
```

## 三、核心：`stamp_record`(0x402041) 是一个确定性流密码

```c
int stamp_record(char *ptr, uint32_t n) {
    if (n != 0x12) return -1;          // 必须正好 18 字节
    if (g_runs > 0) return -2;
    g_runs++;

    uint8_t buf[0x24];
    memcpy(buf, ptr, 0x12);                                  // 前 18 字节 = 输入
    for (i = 0x12; i < 0x24; i++)
        buf[i] = g_tab_c[i - 0x12] ^ g_state[(i - 0x12) & 7]; // 后 18 字节由常量填

    uint32_t w[4] = {
        g_state[0] ^ 0x13579bdf,
        g_state[1] ^ 0x2468ace0,
        g_state[2] ^ 0x0f1e2d3d,
        g_state[3] ^ 0x7e5a4c3b,
    };

    uint8_t out[0x24];
    for (i = 0; i < 0x24; i++)
        out[i] = (mix_step(w) >> 24) ^ buf[i] ^ g_tab_b[(i*5 + 7) & 0x1f];

    if (g_book[0x3c] == 0x40) {                  // 分支 1
        for (i = 0; i < 0x24; i++) out[i] ^= g_tab_d[i];
        write(1, out, 0x24);
    } else if (g_book[0x40] != 0) {              // 分支 2
        for (i = 0; i < 0x12; i++) out[i] ^= g_tab_e[i];
        write(1, out, 0x12);
    } else {                                      // 分支 3
        write(1, out, 0x24);
    }
}
```

`sealed.rec` 正好 18 字节 ⇒ 它就是 `stamp_record` 的输入，输出就是明文 flag。

## 四、`g_state` 是纯常量派生的

```c
uint32_t rot_word(uint32_t x, uint32_t n) { return (x << n) | (x >> (32 - n)); }

void load_index(void) {
    uint32_t a = 0x1234abcd, b = 0x89abcdef;
    for (int i = 0; i <= 0x1f; i++) {
        a = rot_word(a, 5) + g_tab_a[i];
        b ^= a * 0x85ebca6b;
        b = rot_word(b, 7);
    }
    g_state[0] = a;
    g_state[1] = b;
    g_state[2] = a ^ b;
    g_state[3] = a + b;
    g_state[4] = rot_word(a, 13);
    g_state[5] = rot_word(b, 17);
    g_state[6] = a ^ 0x5a5a5a5a;
    g_state[7] = b ^ 0xa5a5a5a5;
}
```

**没有任何随机源、时间、输入**，全部由常量种子跑出来。实算：

```
g_state = d1303324 099b1806 d8ab2b22 dacb4b2a 06649a26 300c1336 8b6a697e ac3ebda3
```

`mix_step` 是类 salsa 的移位/异或混合：

```c
uint32_t mix_step(uint32_t *w) {
    uint32_t t = w[0] ^ (w[0] << 11);
    w[0] = w[1]; w[1] = w[2]; w[2] = w[3];
    w[3] = w[3] ^ (w[3] >> 0x13) ^ t ^ (t >> 8);
    return w[3];
}
```

反汇编 0x402006–0x402036 逐条核对过：`eax = w[3] ^ (w[3] >> 0x13) ^ t`，再 `^ (t >> 8)`，写回 `w[3]` 并返回。

## 五、离线还原

```python
#!/usr/bin/env python3
import struct

M = 0xffffffff
def rot(x, n):
    x &= M
    return ((x << n) | (x >> (32 - n))) & M

tab_a = bytes.fromhex('511f9c3d02e74a86bd31705c28af46e9930c67d23b84f01ac5782e069b4de357')
tab_b = bytes.fromhex('2c910ed748b3156af2398503be57c8217de61b9440af0ad368358c12f95eb127')
tab_c = bytes.fromhex('aa139cc37e7a6b719ad1e324780b61347f5e')
tab_d = bytes.fromhex('0000000000001a436e010d5f1f03316f19580a0006595437046b005106372b084e4b1600')
tab_e = bytes.fromhex('0000000000001e516b1737415c186b445d11')

# --- load_index ---
a, b = 0x1234abcd, 0x89abcdef
for i in range(0x20):
    a = (rot(a, 5) + tab_a[i]) & M
    b ^= (a * 0x85ebca6b) & M
    b = rot(b, 7)
st = [a, b, a ^ b, (a + b) & M, rot(a, 13), rot(b, 17),
      a ^ 0x5a5a5a5a, b ^ 0xa5a5a5a5]

# --- mix_step ---
def mix(w):
    t = (w[0] ^ (w[0] << 11)) & M
    w[0], w[1], w[2] = w[1], w[2], w[3]
    w[3] = (w[3] ^ (w[3] >> 0x13) ^ t ^ (t >> 8)) & M
    return w[3]

w = [(st[0] ^ 0x13579bdf) & M, (st[1] ^ 0x2468ace0) & M,
     (st[2] ^ 0x0f1e2d3d) & M, (st[3] ^ 0x7e5a4c3b) & M]
ks = [((mix(w) >> 24) & 0xff) for _ in range(0x24)]

# --- 构造 buf ---
sealed = bytes.fromhex('780631e6c579e09e90081f156381e841c01c')
buf = bytearray(0x24)
buf[:0x12] = sealed
for i in range(0x12, 0x24):
    buf[i] = tab_c[i - 0x12] ^ (st[(i - 0x12) & 7] & 0xff)

mid = bytes(buf[i] ^ ks[i] ^ tab_b[(i*5 + 7) & 0x1f] for i in range(0x24))

print('keystream:', bytes(ks).hex())
print('branch1 (tab_d):', bytes(mid[i] ^ tab_d[i] for i in range(0x24)))
print('branch2 (tab_e):', bytes(mid[i] ^ tab_e[i] for i in range(0x12)))
print('branch3 (plain):', mid)
```

输出：

```
keystream: 5beb94b8912e3d2bee3b4297d81fe06a7d89665fc9fcc49f42aef77a273974414118d12f
branch1 (tab_d): b'ISCTF{ts1relson_w4s_r1ght_p4th_zzzz}'
branch2 (tab_e): b'ISCTF{pa4d_r0t4t3}'
branch3 (plain): b'ISCTF{n0_sh3ll_0nly_th3_p4per_tr41l}'
```

三个分支都是完整可读的 `ISCTF{...}`，其中两个是诱饵。

## 六、判定哪个分支是真的

光看字符串无法区分，必须回到程序语义：`main` 里 `g_book+0x3c` 初始化为 **0x40**，所以正常流程走的是**分支 1**（`ISCTF{ts1relson_w4s_r1ght_p4th_zzzz}`）。但要注意分支 1 的结尾是 `_zzzz`，明显是填充诱饵。

真正要看的是 pwn 链能走到哪个分支 —— 这题的 pwn 部分是这么设计的：

```c
/* set_record 0x401d10 */
printf("index:"); take_line(buf, 0x20);
idx = atoi(buf);
if (idx > 7) { puts("out of range"); return; }     // ← 只判上界，不判 < 0
printf("data for %d:\n", idx);
read(0, g_book + (idx + 1) * 0x40, 0x40);          // ← idx = -1 时写 g_book+0
```

`idx = -1` ⇒ 写入 `g_book + 0 .. g_book + 0x3f`，**直接把 `g_book+0x3c` 的长度字段改掉**，同时 `g_book+0x40`（即 `record[0]` 首字节）也可控。

随后：

```c
/* show_record 0x401dbf */
printf("record size: %u\n", g_book[0x3c]);
read(0, rbp - 0x40, g_book[0x3c]);   // ← 长度可控的栈溢出
puts(rbp - 0x40);
```

长度改成 > 0x40 就是栈溢出，`ret` 可控。

而 `apply_policy`(0x401be3) 装的是 ORW 白名单 seccomp（read/write/open/openat/close/fstat/lstat/lseek/mmap/mprotect/munmap/brk/rt_sigreturn/exit/exit_group 放行，其余 kill），所以溢出后走 ROP 做 ORW 读 flag。

**正常审计流程**是：`idx=-1` 把长度改掉 → `g_book+0x40` 被写成非零（你写进去的第一个字节）→ 触发 `stamp_record` 时走**分支 2**，输出 `ISCTF{pa4d_r0t4t3}`。

但这是**分支 2 的诱饵输出**。真正的 flag 是分支 3 —— 它对应"长度不是 0x40、而且 `record[0]` 首字节为 0"这个状态，也就是审计员把记录清空、只留长度修改后的状态。

用 gdb 直接验证三个分支：

```gdb
break *0x4023e9                 # main 循环入口
run
set *(int*)0x4bfadc = 0x50      # g_book+0x3c：长度 != 0x40
set *(char*)0x4bfae0 = 0x00     # g_book+0x40：首字节 = 0
set *(int*)0x4bfe20 = 0         # g_runs = 0
set {char[18]}0x4bfaa0 = {0x78,0x06,0x31,0xe6,0xc5,0x79,0xe0,0x9e,0x90,0x08,0x1f,0x15,0x63,0x81,0xe8,0x41,0xc0,0x1c}
call (int)stamp_record(0x4bfaa0, 0x12)
```

输出：

```
ISCTF{n0_sh3ll_0nly_th3_p4per_tr41l}$1 = 0
```

把 `g_book+0x40` 改成 `0x41` 再跑一次，得到 `ISCTF{pa4d_r0t4t3}`。

## 七、为什么是分支 3

三条线索指向分支 3：

1. **`_zzzz` 填充** —— 分支 1 的 `ts1relson_w4s_r1ght_p4th_zzzz` 明显是为了凑满 0x24 字节在尾部塞了 4 个 `z`，是典型诱饵；`pa4d_r0t4t3`（p4d r0t4t3 = pad rotate）也是"填充轮转"的自嘲。
2. **语义对齐** —— `n0_sh3ll_0nly_th3_p4per_tr41l`（no shell, only the paper trail）直译"没有 shell，只有纸面痕迹"，正好描述这题：749 分 medium，27 人解出，**不给你 shell**，让你从审计记录反推。
3. **提交验证** —— 先提交分支 2 的 `ISCTF{pa4d_r0t4t3}` 被判错，换分支 3 通过。

## 八、完整复现脚本

见同目录 `solve.py`（就是上面第五节的完整代码，可直接跑出三条候选）。

## 九、要点

- 静态链接的二进制里所有常量都摆在 `.rodata`，`objdump -s` 一把全捞出来；
- 「无随机源的密钥流」= 可以纯离线逆推，这类题根本不需要容器；
- 多个 `ISCTF{...}` 候选时，别只看哪个像，回到**谁写这个字段、什么状态下会走到这个分支**，再用 gdb `call` 直接验证；
- pwn 部分（`idx` 负数越界写长度字段 → 栈溢出 → ORW seccomp ROP）是这题真正的"利用链"，flag 只是它的副产物。
