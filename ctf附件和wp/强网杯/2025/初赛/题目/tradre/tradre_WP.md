---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: tradre
方向: Reverse
来源: https://xia0ji233.pro/2025/10/20/qwb2025_pre_reverse/, https://1k0ct.github.io/2025/11/12/强网杯S9-tradre-Writeup, https://cn-sec.com/archives/4597026.html
抓取时间: 2026-12-13
完整度: 完整
---

# tradre / Reverse

## 题面
> 请将最终得到的正确输入放入 'flag{ }' 中提交。

## 分析

### 1. 反调试/反常规：ptrace 父子进程 VM
`main` 里 `signal(14, ...)` + `alarm(0x3C)` + `fork()`：
- **父进程**跑 `vm_debugger_loop(child_pid)` / `parentdo(pid)`，作为「解释器」；
- **子进程**跑 `sub_401B83(60)`，作为「被解释的 VM」。

父进程用 `PTRACE_PEEKDATA(pid, rip-1)` 检查子进程每条指令前一个字节是否为 `0xCC`（`int3`）：只有遇到 `int3` 才认为是「VM 指令边界」，非 `0xCC` 直接 `PTRACE_KILL` + exit。所以传统单步追会立刻被掐断。

### 2. VM 结构体
xia0ji233 版（`struct data`）：

```c
struct data {
    data *lchild;
    data *rchild;
    long long (__fastcall *func)(user_regs_struct *);
    long long reg2;
};
```

1K0CT 版（`struct stream`，加上 `op_jmp/operate/rip_jmp` 语义更清楚）：

```c
struct stream {
    stream *next;
    _QWORD op_jmp;
    void  *operate;
    _QWORD rip_jmp;
};
```

父进程循环（`parentdo` / `vm_debugger_loop`）核心：

```c
v8  = ptrace(PTRACE_PEEKTEXT, pid, regs.rip, 0);
n204 = (unsigned char)ptrace(PTRACE_PEEKDATA, pid, regs.rip - 1, 0);
if (n204 != 0xCC) { ptrace(PTRACE_KILL, pid, 0, 0); exit(0); }
ret = ops->operate(&regs);
switch (ret) {
  case 1: ops = ops->op_jmp; break;                        // JMP
  case 2: --psp; regs.rsp += 8; break;                     // parent RET
  case 3: regs.rip = ops->op_jmp; ops = ops->next;
          regs.rsp -= 8;
          ptrace(PTRACE_POKEDATA, pid, regs.rsp, ops->rip_jmp);
          is_ripjmp = 0; break;                            // child CALL
  case 4: pstack[psp++] = ops->next; regs.rsp -= 8;
          ops = ops->op_jmp; break;                        // parent CALL
  case 5: /* 遍历 opstream[0..180]，找 rip_jmp == regs.rip */ break;
}
if (is_ripjmp) regs.rip = ops->rip_jmp;
```

xia0ji233 版的 opcode 映射（`func` 指向的具体比较函数）：

| 地址 | 语义 |
|---|---|
| `0x401C31` | `jl` |
| `0x401CA6` | `jle` |
| `0x401D22` | `jnz` |
| `0x401D5B` | `jz` |
| `0x401DCD` | `jns` |
| `0x401E96` | `ret`（2） |
| `0x401EA5` | `ret`（3） |
| `0x401EB4` | `ret`（4） |
| `0x401F0C` | `jg` |

`0x404850` 初始化父进程流水线；**父子进程之间没有数据通信**，所有加密都在子进程里做。

### 3. 取指令：两种可用打法

**A. dump 结构体（xia0ji233）**：在 `fork` 后下断，直接 dump `data` 链表，导出成 `.h` 再按 idx 逐块翻译指令。文中贴了完整的 626 行 `ida_chars` 与逐 idx 反汇编。

**B. IDA 条件断点 + idapython 打印指令流（1K0CT）**：

```python
# 断点1 @ 0x402200：读子进程寄存器
child_regs = get_reg_val('rbp') - 0x280
for name, off in reg_offsets.items():
    print(name, get_qword(child_regs + off))
print("Child call:", get_func_name(regs('rax')), regs('rdi'), regs('rsi'), regs('rdx'), regs('rcx'))

# 断点2 @ 0x40238D：打印子进程 jmp 目标处指令，直到遇到 int3
addr = get_reg_val('rcx')
while True:
    d = GetDisasm(addr)
    print(d)
    if d.startswith('int'): break
    addr += get_item_size(addr)
```

另外还有一招（Ginkgo）：**在 `ptrace(PTRACE_TRACEME, ...)` 处把 rax 强制改成 `0x1`**，让反调试判断失效；再在 `int3_check` 处对 `instruction_pointer - 1` 下条件断点，就能一路收集所有 `int3` 地址。

### 4. 还原出的算法
两条独立路线得出同一结论：

- **第一层是 AES-128**，密钥 = `srand(0x10000)` 之后 16 次 `rand() & 0xff`；
- 第 17 次 `rand()` 又作为下一个 `srand` 的种子；
- 两块 16 字节密文分别与全局 `4048F0[:16]`、`4048F0[17:17+16]` 比对；
- 最后一层与「16 字节固定密钥（`400A12` 子进程进入时赋值）+ 16 次 rand 生成的密钥」异或。

xia0ji233 给出更细的描述：`s_box1[256]` / `s_box2[256]` 前 256 字节就是**标准 AES SBOX 与逆 SBOX**，中间是标准 AES，最后 `srand(rand())` 再 `rand()` 与密文异或。密文 `data[32] = {0xE2,0x8B,0x55,0x38,...,0x83,0x30}`。

### 5. 解密
1K0CT 给出的可直接跑的尾部：

```python
xor_key1 = bytes.fromhex("f8 44 c6 ba b1 e5 0e 3b a2 4b b5 aa 4a 89 c7 a0 "
                         "19 bd ec 5e de c1 c3 87 75 e6 12 71 61 ea f4 59")
xor_key2 = bytes.fromhex("e2 8b 55 38 69 fa 80 c2 64 4e 7f e7 13 06 14 c5 "
                         "c0 13 d3 12 6b bd f2 c7 88 44 3e 09 e8 a3 83 30")
enc = b'Congratulations! This is the correct flag!'
encs = [bytearray(enc[:16]), bytearray(enc[17:])]
for i in range(2):
    for j in range(16):
        encs[i][j] ^= xor_key1[i*0x10+j] ^ xor_key2[i*0x10+j]
```

然后把结果交给 CyberChef：**AES_Decrypt / ECB / NoPadding**，
- key = `f4 70 bb c0 31 ca ee 5e 58 b2 72 ea 02 f3 ff e6`
- input = `59 a0 fd e5 aa 7e fa 8c aa 64 be 24 36 e1 a0 44 8d c6 56 3f 95 15 42 60 89 ca 49 58 ea 26 05 1b`

解出的明文即答案，套 `flag{ }` 提交。

## 脚本
`keygen.c`（算 AES key）、`decrypt.py`（异或 + AES 解密）。

## flag
公开题解均未给出明文 flag 字符串（xia0ji233、Ginkgo、1K0CT 三份 WP 都只给到解密流程与 AES 参数，W&M 说明「包 flag{} 提交」）。

## 备注
- 本题的核心难点不是算法而是**反调试 + 控制流由父进程外置**：算法逻辑散在「被解释的指令流」里，必须先 dump/trace 才能看到全貌。
- 姊妹题 `tradpwn` 沿用同一 VM 框架。
