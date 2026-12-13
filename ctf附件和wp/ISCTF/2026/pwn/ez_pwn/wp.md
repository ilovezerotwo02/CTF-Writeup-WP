# ez_pwn — ISCTF 2026 (pwn, 499pts, easy)

> 题目：`vmd` 是审计组为日志记录保留的**导入器**。记录里带着一个 **16 字节的密钥**，导入器只回答**候选密钥是否被接受**；密钥以 **32 个十六进制字符**传入。最后一条被接受的记录已经轮换下线，密钥随之丢失，请把它找回来。
> 附件：`vmd`（14608 B）、`session.vmb`（2448 B）

**答案：`5ed9cadfbf6451258e98b68c981c170a`**

---

## 1. 侦察

```
$ file vmd
vmd: ELF 64-bit LSB executable, x86-64, dynamically linked, stripped

$ checksec vmd
Arch:     amd64-64-little
RELRO:    Partial RELRO
Stack:    No canary found
NX:       NX enabled
PIE:      No PIE (0x400000)
SHSTK:    Enabled
IBT:      Enabled
```

非 PIE，基址 0x400000，入口 0x401260，stripped。`strings` 只给出这些有用信息：

```
record self-check: OK
stored key material: 
--audit
record too short / not a record / unsupported revision %u / truncated body
record carries no audit tag / checksum mismatch
vm fault (%d)
   [self-check only, not a validation]
usage: %s <key-hex> <record.vmb>
       %s --audit <record.vmb>
key must be %u hex characters
```

运行一下：

```
$ ./vmd
usage: ./vmd <key-hex> <record.vmb>
       ./vmd --audit <record.vmb>

$ ./vmd --audit session.vmb
record self-check: OK
stored key material: 71784dcd1c054ad7cb79ef0746d394da   [self-check only, not a validation]
```

**这里是出题人埋的第一个陷阱。** 把 `71784dcd1c054ad7cb79ef0746d394da` 直接提交给普通校验路径：

```
$ ./vmd 71784dcd1c054ad7cb79ef0746d394da session.vmb
REJECT
```

REJECT。审计字段解出来的东西**不是密钥**，它在程序里明写着 `[self-check only, not a validation]`。

### 1.1 audit 分支逆向（证明它出不了 flag）

`main` 在 `0x4019e7` 做 `strcmp(argv[1], "--audit")`，命中则 `r15d=1`；`0x401ade` 处 `test r15d,r15d; jne 0x401da8` 转到 audit 路径：

```
0x401da8  eax = code_len
0x401dac  lea eax,[rax+0x30]      ; 要求 code_len + 0x30 <= filesize
0x401daf  cmp rax,rbp
0x401db2  jg  0x401dcf            ; 否则 "record carries no audit tag"
0x401db8  lea rdi,[rbx+rax*1+0x20]  ; rbx+code_len+0x20  →  tag 指针
0x401dbd  call 0x4018d0           ; audit 打印函数
```

`0x4018d0` 全文只有一件事：

```c
puts("record self-check: OK");
printf("stored key material: ");
for (i = 0; i < 16; i++)
    printf("%02x", tag[i] ^ T[i] ^ (0x1d * i));      // T = .rodata 0x402080
puts("   [self-check only, not a validation]");
```

其中 `T = .rodata[0x402080:0x402090] = 3f9a51c7 0de274b6 1c8a47d3 66f0259b`，
`tag = 文件偏移 0x20 + code_len = 0x980` 起 16 字节 `4eff265d 657690aa 3ff68aeb 7c5a27f2`。

**它不读任何外部文件。** 全程序的 `fopen` 只有一处（`0x401a12`），打开的就是命令行给的 record 自身；可执行文件里没有任何 `/flag`、`flag`、`./flag` 字符串，也没有 `open/read/stat/access` 的调用链（`nm -D` 只有 `fopen/fread/fclose/fseek/ftell/fwrite/malloc/free/memcmp/strcmp/strlen/memset/memcpy_chk/printf_chk/fprintf_chk/puts/perror`）。所以 **audit 模式不可能出 flag**，它只是个误导。

顺带记一个差异：audit 路径**跳过了 checksum 校验**（普通路径在 `0x401b20`–`0x401b3e` 才算 `sum(code)*31 + csum_bias`）。

---

## 2. 记录格式

`main`（`0x401a94` 起）解析 `session.vmb`：

| 偏移 | 类型 | 本样本值 | 含义 |
|---|---|---|---|
| 0x00 | char[4] | `7f 56 4d 42` = `\x7fVMB` | magic |
| 0x04 | u8 | `03` | revision，必须 == 3 |
| 0x06 | u16 | `0x0000` | VM 入口 pc |
| 0x08 | u32 | `0x960` | code_len |
| 0x0c | u32 | `0x6d2e41a7` | csum_bias |
| 0x10 | u32 | `0x6d643009` | csum |
| 0x14 | u32 | `0` | data_off |
| 0x18 | u32 | `0` | data_len |
| 0x20 | byte[code_len] | — | 字节码 |
| 0x20+code_len | byte[16] | `4eff265d…` | audit tag（文件末尾，`0x980..0x990`） |

文件总长正好是 `0x20 + code_len + 0x10 = 0x990 = 2448`，tag 就是最后 16 字节；audit 路径的守卫 `code_len + 0x30 <= filesize` 也正好卡在这个长度上。

校验和算法（`0x401b20`–`0x401b36`）：

```c
sum = 0;
for (i = 0; i < code_len; i++) sum += code[i];      // 32 位
real = sum * 31 + csum_bias;                        // 32 位
if (real != csum) error("checksum mismatch");
```

实测 `31 * 114014 + 0x6d2e41a7 = 0x6d643009` ✓，且 `code_len + 0x20 = 0x980` 正好接上 tag。

---

## 3. 虚拟机逆向

### 3.1 上下文布局

`main` 里 `malloc(0x1032c)` 拿到 VM 上下文 `ctx`（`0x401b62`），调用 `0x401959(ctx, csum_bias)` 初始化：

```c
memset(ctx, 0, 0x1032c);
k = ((bias>>8) ^ (bias>>16) ^ bias ^ (bias>>24)) & 0xff;       // = 0xa5
for (op = 0; op < 256; op++)
    ctx[0x10020 + op] = sbox[k ^ op];                          // sbox = .rodata 0x4020a0
```

| 偏移 | 内容 |
|---|---|
| `ctx+0x00000` | 8 个 u32 寄存器，索引一律 `&7` |
| `ctx+0x00020` | 0x10000 字节线性内存（16 位地址空间），字节码被 `memcpy` 到这里 |
| `ctx+0x10020` | 256 字节 **raw → opcode 派发表** |
| `ctx+0x10120` | pc（u32） |
| `ctx+0x10124` | cmpeq 写入的标志位 |
| `ctx+0x10128` | 输出缓冲，`ctx+0x10328` 是长度 |

之后 `main` 把候选密钥（16 字节，`movdqa/movups`）写到 `ctx+0xf020`，即 **VM 内存地址 `0xf000`**；再 `ctx[0x10120] = entry`，调 `0x401417` 跑 VM。跑完 `ctx+0x10328 != 0` 就 `fwrite(ctx+0x10128, 1, len, stdout)`。

**关键：`ACCEPT`/`REJECT` 完全由字节码自己 `putc` 出来，宿主不做任何判断。** VM 返回值非 0 才是 `vm fault (%d)`。

### 3.2 取指

```c
// 0x40148c
op_pc = pc;  pc = pc + 1;  raw = mem[op_pc];  op = disp[raw];
if (op > 0x16) return 0xffffffff;      // 0x401857  -> vm fault
```

派发表是 0..255 的一个置换，所以**磁盘上看到的字节不等于 opcode**。这张表必须从运行中的进程 dump（或者按上面的公式自己算）。从 gdb 在 `0x401417` 断点 dump `ctx+0x10020` 得到的 256 字节（见 `exp.py` 里的 `DISP` 常量）。

### 3.3 指令集

23 个 opcode，跳转表在 `.rodata 0x402020`（23 × 4 字节相对偏移，base `0x402020`）。

| op | 名称 | 语义 | handler |
|---|---|---|---|
| 0 | nop | — | 0x401472 |
| 1 | mov | `R[d&7] = R[s&7]` | 0x401450 |
| 2 | ldi | `R[d&7] = imm32` | 0x4014bc |
| 3 | addi | `R[d&7] = R[s&7] + imm32` | 0x4014dc |
| 4 | ld32 | `R[d&7] = LE32(mem[R[s&7] & 0xffff])` | 0x401511 |
| 5 | st32 | `mem[R[d&7] & 0xffff] = LE32(R[s&7])` | 0x40156d |
| 6 | ldb | `R[d&7] = mem[R[s&7] & 0xffff]` | 0x4015c4 |
| 7 | stb | `mem[R[d&7] & 0xffff] = R[s&7] & 0xff` | 0x4015f3 |
| 8 | add | `R[d&7] += R[s&7]` | 0x401624 |
| 9 | sub | `R[d&7] -= R[s&7]` | 0x40164b |
| 10 | xor | `R[d&7] ^= R[s&7]` | 0x401678 |
| 11 | **shl（字面量）** | `R[d&7] <<= (byte & 0x1f)` | 0x40169f |
| 12 | **shr（字面量）** | `R[d&7] >>= (byte & 0x1f)` | 0x4016c2 |
| 13 | **mul（字面量）** | `R[d&7] *= (byte & 0xff)` | 0x4016e5 |
| 14 | and | `R[d&7] &= R[s&7]` | 0x40170f |
| 15 | cmpeq | `flag = (R[d&7] == R[s&7])` | 0x401736 |
| 16 | je | `flag != 0` 才 `pc = imm32` | 0x40176b |
| 17 | jne | `flag == 0` 才 `pc = imm32` | 0x40178b |
| 18 | jmp | `pc = imm32` | 0x4017ab |
| 19 | putc | `out[len++] = R[d&7] & 0xff`（`len > 0x1ff` 丢弃） | 0x4017be |
| 20 | halt | `return 0` | 0x401442 |
| 21 | shl（寄存器） | `R[d&7] <<= (R[s&7] & 0x1f)` | 0x4017f5 |
| 22 | shr（寄存器） | `R[d&7] >>= (R[s&7] & 0x1f)` | 0x40181c |

**我踩过的三个坑（也是这题最容易翻车的地方）：**

1. **`op11/op12/op13` 的第二个操作数字节是「字面量」，不是寄存器索引。** 反汇编出来写成 `shl r5, 3` 很容易被误读成「左移 r3 里存的值」。看 handler 才清楚：`0x40169f` 是 `shl DWORD PTR [rbx+rdx*4], cl`，`cl` 直接取自指令流里的那个字节。真正的寄存器移位是 `op21/op22`。这一条搞反，整个密钥模型的移位层就是错的。
2. **`ld32/st32` 越界不中止**：地址 `a+i > 0xffff` 的字节按 0 计入（`ld32`）或直接跳过（`st32`），不是报错。
3. **pc 跑过 0xffff 是干净 halt**（返回 0），不是 fault；只有 `op > 0x16` 才 fault。

另外 `op16 je` 是 **flag 置位才跳**，`op17 jne` 是 **flag 清零才跳** —— 名字和 x86 的顺序直觉相反，别看错。

### 3.4 反汇编器

按上表写好长度规则（`op 2/3/16/17/18` 各带一个 4 字节立即数），就能线性反汇编。但**字节码前段是自解密 stub**，直接反汇编到 `0x0539` 就会撞上垃圾。

解法：用自己写的模拟器跑到 halt，把 `mem[0:0x960]` 整块 dump 出来（`decrypted_code.bin`），此时 `0x539` 之后已经被 stub 解密好了。实测第一处与磁盘不同的字节正是 **`0x0539`**。

---

## 4. 字节码逐段还原

解密后的镜像 582 行反汇编。结构非常清楚：前三段造表，中间是 16 字节密钥的变换流水线，最后逐字节比对。

### 4.1 `0x0000–0x002b` 建 E000 索引表

```asm
0000: ldi r0, 0        ; i = 0
0006: ldi r1, 0xe000   ; base
000c: ldi r6, 0x100
0012: mov r3, r1
0015: add r3, r0
0018: stb [r3], r0     ; mem[0xe000+i] = i
001b: ldi r7, 1
0021: add r0, r7
0024: cmpeq r0, r6
0027: jne 0x0012
```

`mem[0xe000 + i] = i`，i = 0..0xff ⇒ 得到恒等表。

### 4.2 `0x002c–0x0098` Fisher-Yates 打乱成 S 盒

```asm
002c: ldi r0, 0xff    ; i = 255
0032: ldi r5, 0x5b    ; x = 0x5b
0038: ldi r7, 0xff
003e: ldi r6, 0
0044: mov r3, r5
0047: mul r3, 113     ; 字面量 0x71 ！op13 的第二操作数是立即数，不是寄存器
004a: ldi r4, 0x2b
0050: add r3, r4
0053: and r3, r7
0056: mov r5, r3      ; x = (x*0x71 + 0x2b) & 0xff
0059: mov r2, r0
005c: shr r2, 2       ; 字面量 2 ！i >> 2
005f: xor r3, r2      ; idx = x ^ (i>>2)
0062: mov r2, r1
0065: add r2, r3
0068: ldb r6, [r2]    ; t = mem[base + idx]
006b: mov r2, r1
006e: add r2, r0
0071: ldb r4, [r2]    ; u = mem[base + i]
0074: mov r2, r1
0077: add r2, r0
007a: stb [r2], r6    ; mem[base+i]   = t
007d: mov r2, r1
0080: add r2, r3
0083: stb [r2], r4    ; mem[base+idx] = u
0086: ldi r3, 1
008c: sub r0, r3
008f: ldi r6, 0
0095: cmpeq r0, r6
0098: jne 0x0044
```

按实际字节（`0044: 4d 03 05 | 0047: 57 03 71 | 004a: 56 04 2b ...`）读，`mul r3, 113` 的乘数是 **0x71=113**（`0x5b` 只是寄存器 r5 的初值），`shr r2, 2` 的移位量是 **2**。所以 LCG 是：

```
x = 0x5b
for i = 255 downto 1:
    x = (x*0x71 + 0x2b) & 0xff
    idx = (x ^ (i>>2)) & 0xff
    swap(t[i], t[idx])
```

（注意 `op13 mul`、`op11/op12 shl/shr` 的第二个操作数字节在虚拟机里是**立即数**，反汇编器若按 `&7` 当寄存器打印就会得出 x*5 / i>>1 这种错误结果 —— 这正是我第一版 wp 写错的原因，也是本题的第一个坑。）

结果就是 256 字节的置换表（`E000`），也就是流水线里的 **S 盒**：

```
0070cfceb4d7610acb0b72ca368534e67f1bc5788c7b101adbd30904dd57138e
e5c123ff200f4cd40d42daf3602743f1e33b1d5439e8d1aee728f53cb53801dc
5d4b90c6b6e9654a1163f07df9257449e1d2fb999fabde5a553e146f5e8fb32
1416b873224ed17eeaca40708f67a5947d9154ed0224f64a1af2c46969da0935
0b88b75c92e05bf8a06035b40562f48e2df9bd5f453fc189a353fcc86e4d866
adefa92b3791a380aaa71277973162c36d67bb2916522633ba7c68890cb1f7c4
f21c88a53a7e58fe30bcf86ec0ec8dbec78195516a2a02792d5f9e5c82b0a244
4dfdeb9c92d63d73ea19b2e0a86cc298bdb71f0eb9c84584facd7694a671831e69
```

### 4.3 `0x009d–0x0100` 自解密

```asm
009d: ldi r0, 0        ; i = 0
00a3: ldi r6, 0xf2     ; 242 字节
00a9: ldi r7, 0xff
00af: mov r3, r0
00b2: mul r3, 7       ; 字面量 7，即 i*7（不是 i*255！）
00b5: ldi r4, 3
00bb: add r3, r4       ; + 3
00be: and r3, r7       ; & 0xff
00c1: ldi r4, 0xe000
00c7: add r4, r3
00ca: ldb r4, [r4]     ; E000[(i*7+3)&0xff]
00cd: mov r5, r0
00d0: mul r5, 53      ; 字面量 53，即 i*53（不是 i*i！）
00d3: ldi r3, 0xb
00d9: add r5, r3       ; + 0x0b
00dc: and r5, r7
00df: xor r4, r5       ; ^ ((i*53+0xb)&0xff)
00e2: ldi r3, 0x539
00e8: add r3, r0
00eb: ldb r5, [r3]
00ee: xor r5, r4
00f1: stb [r3], r5     ; mem[0x539+i] ^= key
00f4: ldi r3, 1
00fa: add r0, r3
00fd: cmpeq r0, r6
0100: jne 0x00af
```

$$\text{mem}[0x539+i] \mathrel{\oplus}= \text{E000}[(i\cdot 7+3) \bmod 256] \oplus ((i\cdot 53+0x0b) \bmod 256),\quad i=0\ldots 241$$

解出来的正是 `0x539` 之后的校验代码 —— 它恰好是 242 字节。

### 4.4 `0x0105–0x0189` 造常量表 B000（0x56 字节）

```asm
011d: mov r3, r0
0120: shr r3, 4        ; i >> 4
0123: mul r3, 19       ; * 19
0126: mov r4, r0
0129: ldi r5, 0xf
012f: and r4, r5       ; i & 0xf
0132: mul r4, 31       ; * 31
0135: mov r5, r2
0138: mul r5, 137      ; prev * 137
013b: ldi r1, 0x49
0141: add r5, r1       ; + 0x49
0144: add r5, r3
0147: add r5, r4
014a: and r5, r7       ; & 0xff
014d: mov r2, r5       ; prev = r5
0150: mov r3, r0
0153: mul r3, 13       ; i * 13
0156: ldi r1, 0x7
015c: add r3, r1       ; + 7
015f: and r3, r7       ; & 0xff
0162: ldi r4, 0xe000
0168: add r4, r3
016b: ldb r4, [r4]     ; E000[(i*13+7)&0xff]
016e: xor r5, r4
0171: ldi r3, 0xb000
0177: add r3, r0
017a: stb [r3], r5     ; B000[i] = r5
```

```
x = 0x2b
for i in 0..0x55:
    x = (x*137 + 0x49 + (i>>4)*19 + (i&15)*31) & 0xff
    B000[i] = x ^ E000[(i*13 + 7) & 0xff]
```

得到：

```
B000[0x00:0x10] = 4698fa7a7a4b86b0f70d8c3dbdd1966d
B000[0x10:0x20] = da7c8bf367570d5a8f275e0639188187
B000[0x20:0x30] = 38e255af86378208004163bcfe1b6404
B000[0x30:0x40] = bc088dc3dc3c24e624a6a4580f213fde
B000[0x40:0x50] = d29354f014c4dd3cb1d98b0c3449b6b1   ← 最终比对目标
B000[0x50:0x56] = 1942631cd4e1
```

后 6 字节是全流程的旋钮：`b050..b053` 是四个 dword 的加盐，`b054` 编码旋转参数，`b055` 是链式累加的种子。

### 4.5 `0x018e–0x0229` 造置换表 B100（16 项）

```asm
01a0: mem[0xb100+i] = i          ; i = 0..0xf（先初始化成恒等置换）
...
01ba: ldi r0, 0xf                ; i = 15
01c0: ldi r5, 0x37               ; x = 0x37
01cc: ldi r6, 0x0
01d2: mov r3, r5
01d5: mul r3, 97                 ; 字面量 0x61，x*97
01d8: ldi r4, 0x1d
01de: add r3, r4                 ; + 0x1d
01e1: and r3, r7                 ; & 0xf    (r7 = 0xf)
01e4: mov r5, r3                 ; x = (x*0x61+0x1d) & 0xf
01e7: mov r2, r0
01ea: shr r2, 1                  ; 字面量 1，i >> 1
01ed: xor r3, r2
01f0: and r3, r7                 ; idx = (x ^ (i>>1)) & 0xf
01f3: ... swap(mem[0xb100+i], mem[0xb100+idx]) ...
021d: sub r0, 1
0226: cmpeq r0, r6
0229: jne 0x01d2
```

同样是 Fisher-Yates，只是 16 项、模 0xf：

```
x = 0x37
for i = 15 downto 1:
    x = (x*0x61 + 0x1d) & 0xf
    idx = (x ^ (i>>1)) & 0xf
    swap(p[i], p[idx])
```

```
B100 = 0a 09 08 05 01 04 00 03 0c 0e 0f 0d 02 0b 06 07
```

### 4.6 `0x022e–0x0626` 密钥变换流水线

五段 S/P/X 阶梯，然后旋转：

| 地址 | 变换 |
|---|---|
| `0x022e` | `c[i] = key[i]`（从 `mem[0xf000]` 拷到 `mem[0xc000]`） |
| `0x0263` | **S**：`c[i] = E000[c[i]]` |
| `0x02a4` | **P**：`c100[i] = c[B100[i]]`，`0x02e5` 拷回 |
| `0x031a` | **X₀**：`c[i] ^= B000[0x00+i]` |
| `0x0355` | S |
| `0x0396` | P |
| `0x040c` | **X₁**：`c[i] ^= B000[0x10+i]` |
| `0x0447` | S |
| `0x0488` | P |
| `0x04fe` | **X₂**：`c[i] ^= B000[0x20+i]` |
| `0x0539` | **X₃**：`c[i] ^= B000[0x30+i]` |
| `0x0574` | P |
| `0x05ea` | S |

### 4.7 `0x062b–0x0652` 从 b054 取旋转参数

```asm
062b: ldi r3, 0xb054
0631: ldb r3, [r3]      ; r3 = b054 = 0xd4
0634: mov r4, r3
0637: shr r4, 3         ; r4 = 0xd4 >> 3 = 0x1a
063a: stb [0xc200], r4
0643: ldi r5, 0x7
0649: and r3, r5        ; r3 = 0xd4 & 7 = 4
064c: stb [0xc201], r3
```

`sh = (b054 >> 3) & 0xf = 0xa`，`n = b054 & 7 = 4`。

### 4.8 `0x0655–0x071d` 位置置换 + 半字节旋转

```asm
0655: for i in 0..0xf:
0661:   c100[(i + c200) & 0xf] = c000[i]      ; 位置置换
...
06a2: for i in 0..0xf:
06ae:   r4 = c100[i]
06b7:   r5 = c100[(i+1) & 0xf]
06e1:   r1 = c201                              ; n = 4
06e4:   r2 = r4
06e7:   shlv r2, r1                            ; r4 << n
06ea:   r3 = 0xff
06f0:   and r2, r3                             ; & 0xff
06f9:   r7 = 8 - r1                            ; 8 - n = 4
06ff:   shrv r5, r7                            ; r5 >> (8-n)
0702:   r2 += r5
070e:   c000[i] = r2                           ; out[i] = (c[i]<<n) + (c[i+1]>>(8-n))
```

即

$$\text{out}[i] = \left( (\text{pre}[i] \ll n) \;\&\; 0\text{xff} \right) + \left( \text{pre}[(i+1) \bmod 16] \gg (8-n) \right)$$

由于 `n = 4`，这是纯粹按 **半字节** 的配对：`out[i]` 的高 4 位来自 `pre[i]` 的低 4 位，低 4 位来自 `pre[i+1]` 的高 4 位。

### 4.9 `0x0722–0x07f7` 四个 dword 各自混合

每个 dword（`c000`、`c004`、`c008`、`c00c`）独立做同一件事：

```asm
0722: ldi r3, 0xc000
0728: ld32 r4, [r3]      ; w
072b: mov r5, r4
072e: shl r5, 5          ; w << 5
0731: add r4, r5         ; w + w*32 = w*33
073a: ldb r5, [0xb050]   ; k = b050
073d: add r4, r5         ; y = w*33 + k
0740: mov r5, r4
0743: shl r5, 11         ; y << 11
0746: mov r2, r4
0749: shr r2, 21         ; y >> 21
074c: add r5, r2         ; rol32(y, 11)
0755: st32 [r3], r5
```

$$y = (w \cdot 33 + k_d) \bmod 2^{32},\qquad w' = \mathrm{ROL32}(y, 11)$$

`k_d` 依次取 `b050=0x19`、`b051=0x42`、`b052=0x63`、`b053=0x1c`。

### 4.10 `0x07fa–0x0848` 链式累加

```asm
07fa: ldi r3, 0xb055
0800: ldb r5, [r3]        ; acc = b055 = 0xe1
0803: ldi r0, 0           ; i = 0
080f: ldi r3, 0xc000
0815: add r3, r0
0818: ldb r4, [r3]        ; r4 = c000[i]
081b: add r5, r4          ; acc += c[i]
081e: mov r2, r0
0821: mul r2, 7           ; i * 7
0824: add r5, r2          ; acc += i*7
0827: ldi r3, 0xff
082d: and r5, r3          ; & 0xff
0839: stb [0xc100+i], r5  ; c100[i] = acc
0848: jne 0x080f
084d: ... c000[i] = c100[i] ...
```

$$\text{acc} \leftarrow (\text{acc} + c[i] + 7i) \bmod 256,\qquad c[i] \leftarrow \text{acc}\quad (i=0\ldots15)$$

种子 `acc = b055 = 0xe1`。

### 4.11 `0x0882–0x08ca` 终局比较

```asm
0882: ldi r1, 0            ; sum = 0
0894: ldb r4, [0xc000+i]   ; c[i]
08a9: ldb r5, [0xb040+i]   ; target[i]
08ac: xor r4, r5
08b8: stb [0xd000+i], r4
08bb: add r1, r4           ; sum += c[i] ^ target[i]
08cf: ldi r7, 0
08d5: cmpeq r1, r7         ; flag = (sum == 0)
08d8: je  0x091f           ; -> "ACCEPT\n"
08dd: jmp 0x08e2           ; -> "REJECT\n"
```

判据是 $\sum_i (c[i] \oplus \text{target}[i]) = 0$。每一项都非负，和为零 **当且仅当** 每一项都是零 —— 所以本质就是 16 字节精确相等。出题人这里写得像「异或校验和」，其实退化成逐字节比较了。

---

## 5. 密钥恢复

### 5.1 正向

把上面 4.6–4.10 串起来：

```
c = key[0:16]
c = S(P(S(P(S(c) ^ X0) ...)))      # 5 段阶梯: S P X0 / S P X1 / S P X2 X3 P S
c = ROT(c, sh=0xa, n=4)
for d in 0..3: w = LE32(c[4d:4d+4]); c[4d:4d+4] = LE32(ROL32(w*33 + B000[0x50+d], 11))
acc = B000[0x55]
for i in 0..15: acc = (acc + c[i] + i*7) & 0xff; out[i] = acc
需要 out == B000[0x40:0x50]
```

为了不手抄出错，我写了 `exp.py` 里的 `VM` 类（与真实 vmd 逐字节一致的模拟器），先用零密钥跑一遍，在 `0x0882` 处打断点，直接抓 `E000`/`B000`/`B100` 三张表 —— **这些表是字节码自己算出来的，不需要人肉复现生成逻辑**，也就绕开了「我读错某条 mul 的因子」的风险。

然后验证正向模型：对 4 组随机密钥，`forward(k)` 必须和模拟器在 `0x0882` 处的 `c000` 逐字节相等。实测全部一致（`exp.py` 里的 `[*] self-test` 那行）。

### 5.2 逐层求逆

从 `target` 开始倒推，每一步都是精确可逆的：

1. **链式累加**：$\text{pre}[i] = \text{out}[i] - \text{out}[i-1] - 7i \pmod{256}$，其中 $\text{out}[-1] = b055$。
2. **dword 混合**：$y = \mathrm{ROR32}(z, 11)$，$w = (y - k_d)\cdot 33^{-1} \bmod 2^{32}$（`33` 在模 $2^{32}$ 下可逆，逆元 $= 0\text{x}c0c0c0c1$）。
3. **旋转**：`out[i]` 的高 4 位是 `pre[i]` 的低 4 位，低 4 位是 `pre[i+1]` 的高 4 位，所以一趟线性扫描就能精确还原 `pre`：`pre[i] = ((out[i-1] & 0xf) << 4) | (out[i] >> 4)`。再去掉位置置换：`s[(i+sh) & 0xf] = pre[i]`。
4. **阶梯**：按相反顺序套 `INV_E`（S 盒逆）、`INV_P`（置换逆）、`^B000[0x30..]`、`^B000[0x20..]`、… 一直到 `^B000[0x00..]`。

**我在这里翻过一次车**：链式累加求逆时把符号写成了 `out[i] - out[i+1] - 7i`（应该是减**前一项**）。结果逆出来 `e49be1ece088fa539565a71359fb4101`，forward 回去是 `f02f6ed2aefee58611e937b68e790c11` ≠ target，模拟器判 REJECT。做了一次往返自检（随机 key → forward → 逆回来 → 比对）就定位到了。

### 5.3 结果

```
[+] recovered key (32 hex) = 5ed9cadfbf6451258e98b68c981c170a
[+] forward(key)           = d29354f014c4dd3cb1d98b0c3449b6b1
[+] target                 = d29354f014c4dd3cb1d98b0c3449b6b1
```

用真实二进制复验：

```
$ ./vmd 5ed9cadfbf6451258e98b68c981c170a session.vmb
ACCEPT
$ echo $?
0

$ ./vmd 00000000000000000000000000000000 session.vmb
REJECT

$ ./vmd 71784dcd1c054ad7cb79ef0746d394da session.vmb
REJECT
```

**密钥 = `5ed9cadfbf6451258e98b68c981c170a`**

这也是这道题「只能回答候选密钥是否被接受」的题面所描述的东西：`vmd` 就是个 1-bit oracle，而字节码里的变换全是可逆的，一次 dump 表 + 一次解析求逆就够，不需要真的去猜。

---

## 6. exp

`exp.py`（纯静态，只依赖 `session.vmb`，不需要 `vmd`）。记录文件会自动在 `./`、`./x/`、脚本同级目录里查找，所以直接跑就行：

```bash
$ python3 exp.py                            # 自动定位 session.vmb 并恢复密钥
$ python3 exp.py --check                    # 额外用真实 vmd 二进制自证
$ python3 exp.py x/session.vmb --check      # 显式指定记录路径
$ python3 exp.py x/session.vmb HOST PORT    # 提交到远端并抓 ISCTF{...}
```

在干净目录（只有 `exp.py` + `x/{vmd,session.vmb}`）里的实测输出：

```
[*] record      : ./x/session.vmb  (2448 bytes)
[*] code_len    : 0x960   entry: 0x0   csum_bias: 0x6d2e41a7
[*] checksum    : 0x6d643009  OK
[*] audit tag   : 71784dcd1c054ad7cb79ef0746d394da   (vmd --audit output, NOT the key)
[*] tables      : E000(256B) B000(0x56B) B100(16B) harvested
[*] target      : d29354f014c4dd3cb1d98b0c3449b6b1
[*] rotate      : sh=10 n=4
[*] self-test   : forward model == emulator on 4 random keys
[+] recovered key (32 hex) = 5ed9cadfbf6451258e98b68c981c170a
[+] forward(key)           = d29354f014c4dd3cb1d98b0c3449b6b1
[+] VM verdict             = b'ACCEPT\n'
[+] local check            = ACCEPT
[*] ./x/vmd 5ed9cadfbf6451258e98b68c981c170a ./x/session.vmb
    rc=0 stdout='ACCEPT' stderr=''
```

exp 的核心思路：

1. `load_record()` 解析并验证记录（magic / rev / code_len / checksum）。
2. `harvest_tables()` 用零密钥跑一遍字节码，在 `0x0882` 处快照 `E000`/`B000`/`B100` —— 不依赖人肉复现造表逻辑。
3. 正向模型自测：4 组随机密钥，`forward(k)` 必须等于模拟器在 `0x0882` 处的 `c000`。
4. `Cipher.solve()` 逐层求逆（链式累加 → dword 混合 → 旋转 → S/P/X 阶梯）。
5. 再用模拟器跑一遍确认 `ACCEPT`。
6. `--check` 可选地调用真实 `./vmd` 做交叉验证；带 `HOST PORT` 时提交并抓 flag。

关键代码（求逆部分，`exp.py:Cipher.solve`）：

```python
def solve(self):
    tgt = list(self.target)

    # undo chained add:  out[i] = out[i-1] + c[i] + i*7
    pre = [0] * 16
    prev = [self.B[0x55]] + tgt          # prev[i] = out[i-1]
    for i in range(16):
        pre[i] = (prev[i + 1] - prev[i] - i * 7) & 0xFF

    # undo per-dword mix:  y = ror32(z,11);  w = (y - k) * 33^-1 mod 2^32
    for d in range(4):
        z = int.from_bytes(bytes(pre[4 * d:4 * d + 4]), 'little')
        y = ((z >> 11) | (z << 21)) & M32
        w = ((y - self.B[0x50 + d]) * self.inv33) & M32
        pre[4 * d:4 * d + 4] = list(w.to_bytes(4, 'little'))

    # undo rotate (nibble pairing, exact)
    t = [0] * 16
    for i in range(16):
        t[i] = ((pre[(i - 1) & 0xF] & 0x0F) << 4) | (pre[i] >> 4)
    s = [t[(i + self.sh) & 0xF] for i in range(16)]

    # undo the S/P/X ladder in reverse
    s = [self.invE[x] for x in s]                     # S
    s = [s[self.invP[i]] for i in range(16)]          # P
    s = [s[i] ^ self.B[0x30 + i] for i in range(16)]  # X3
    s = [s[i] ^ self.B[0x20 + i] for i in range(16)]  # X2
    s = [s[self.invP[i]] for i in range(16)]          # P
    s = [self.invE[x] for x in s]                     # S
    s = [s[i] ^ self.B[0x10 + i] for i in range(16)]  # X1
    s = [s[self.invP[i]] for i in range(16)]          # P
    s = [self.invE[x] for x in s]                     # S
    s = [s[i] ^ self.B[0x00 + i] for i in range(16)]  # X0
    s = [s[self.invP[i]] for i in range(16)]          # P
    s = [self.invE[x] for x in s]                     # S
    return bytes(s)
```

---

## 7. 小结

| 环节 | 要点 |
|---|---|
| 陷阱一 | `--audit` 打印的 `71784dcd…` 是混淆过的自我校验字段，**不是密钥**，提交必 REJECT |
| 陷阱二 | 派发表 `disp[raw]` 由 `csum_bias` 派生，**磁盘字节 != opcode**，必须运行时 dump 或按公式复现 |
| 陷阱三 | 字节码 `0x539` 起是自解密段，静态反汇编到那里就断了 |
| 陷阱四 | `op11/12/13` 的第二操作数是**字面量**，不是寄存器（`op21/22` 才是寄存器版） |
| 陷阱五 | `op16 je` 在 flag **置位**时跳，`op17 jne` 在 flag **清零**时跳，与 x86 命名直觉相反 |
| 正解 | 自写 VM 模拟器 → 零密钥跑一遍抓三张表 → 手写正向模型并用模拟器验证 → 逐层解析求逆 |
| 关键教训 | 求逆一定要做往返自检（随机 key → forward → 逆回来），链式累加的索引和符号写错一次就会得到一个「看起来很像」的错密钥 |

**密钥：`5ed9cadfbf6451258e98b68c981c170a`**
