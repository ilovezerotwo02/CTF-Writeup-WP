---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: mips
方向: Reverse
来源: https://github.com/CTF-Archives/2024-qwbs8, https://cn-sec.com/archives/3354853.html, https://cn-sec.com/archives/3363093.html, https://blog.wm-team.cn/index.php/archives/85, https://blog.s1um4i.com/2024-QWBCTF, https://blog.xmcve.com/2024/11/04/强网杯2024-Writeup, https://aar0n3906.github.io/2024/11/28/强网杯2024部分re, https://fanshanng.cn/p/qwbs8, https://cn-sec.com/archives/3364589.html
抓取时间: 2026-12-13
完整度: 完整
---

# mips（Reverse · 强网杯 2024 初赛）

## 题面

> Someone has found the mips binary, along with an emulator to execute it. What can you find in them?
>
> USAGE：./emu ./mips_bin

## 分析

附件给了一个 MIPS 二进制 `mips_bin` 和一个**魔改过的 QEMU 模拟器** `emu`（12.7MB），用法 `./emu ./mips_bin`。

坑点：程序里有一段**假 opcode**，跑出来的 `flag{dynamic_reverse}` 是假的（`ida_chars[21]` 与 `printf("%c", ida_chars[temp++]^i)`，`i` 从 21 递减，属于诱饵）。

真 flag 藏在 `emu` 的加密逻辑里。定位方法：

1. 先确认 `emu` 基于哪个版本：`strings ./emu | grep -i "qemu.*version"`；
2. 下载官方对应版本（本题是 qemu-6.2.0）并**带调试符号**编译，之后用 IDA 全量导入符号，与 `emu` 对比找出作者改动的函数。

改动的关键函数：`cpu_loop`(`sub_29ED1E`)、`tb_gen_code`(`sub_3A0FF7`，插入加密 flag 的函数)、`do_syscall`(`sub_3EAE62`)、`do_syscall1`(`sub_3DE49E`，魔改 `NR_read`/`NR_write` 分支)；可疑的 RC4 在 `sub_33D48E`。

密文 `unk_B9CA80[23] = {0xC4,0xEE,0x3C,0xBB,0xE7,0xFD,0x67,0x1D,0xF8,0x97,0x68,0x9D,0x0B,0x7F,0xC7,0x80,0xDF,0xF9,0x4B,0xA0,0x46,0x91,0x00}`，另有 `swap(inputflag,7,11)`、`swap(inputflag,12,16)` 两次交换。

RC4 被魔改（KSA/PRGA 都掺了 `dead = {0xDE,0xAD,0xBE,0xEF}` 与 `xors = 0xa`），没法直接解，于是**逐字节爆破 ASCII 0x30–0x7f**，验证「结果全是可打印字符」。

## 编译带符号的 qemu-6.2.0

```
#下载官方完整包（已含子模块）
wget https://download.qemu.org/qemu-6.2.0.tar.xz          # 官方源，子模块都齐了

tar -xf qemu-6.2.0.tar.xz
cd qemu-6.2.0

#一次性配置 + 编译
export CFLAGS="-g -O0"
export CXXFLAGS="-g -O0"

./configure --target-list=x86_64-softmmu \
            --disable-werror \
            --enable-debug \
            --disable-strip

make -j$(nproc)
```


## 密文与密钥

```
cipher  = C4 EE 3C BB E7 FD 67 1D F8 97 68 9D 0B 7F C7 80 DF F9 4B A0 46 91
key     = "6105t3"
dead    = DE AD BE EF
xors    = 0x0a
swap    = (7,11) 与 (12,16)
```

## 解密脚本（C 语言，W&M 版思路）

```c
// rc4_init(key="6105t3") -> KSA 时把 dead[4] 掺进 S 盒
// rc4(input, xors=0xa)   -> PRGA 每轮与 dead[j&3] 异或，输出再 rol 5/4/3/3 并异或 DE AD BE FB
// 对每一位明文尝试 0x30..0x7f，若全部落在可打印区间则接受
```


## 解密脚本（Python，x_fanshanng 版，可整段跑）

```python
def rol(x, n):
    return ((x << n) | (x >> (8 - n))) & 0xff

cipher = [0xC4,0xEE,0x3C,0xBB,0xE7,0xFD,0x67,0x1D,0xF8,0x97,0x68,0x9D,
          0x0B,0x7F,0xC7,0x80,0xDF,0xF9,0x4B,0xA0,0x46,0x91]
cipher[7], cipher[11] = cipher[11], cipher[7]
cipher[12], cipher[16] = cipher[16], cipher[12]
cipher = [c ^ 0xa for c in cipher]

# 标准 KSA，key = "6105t3"
S = list(range(256))
j = 0
for i in range(256):
    j = (j + S[i] + "6105t3"[i % 6].encode()[0]) & 0xff
    S[i], S[j] = S[j], S[i]

# 22 轮 PRGA（含 dead 异或与 rol 混淆）
dead = [0xDE, 0xAD, 0xBE, 0xEF]
i = j = 0
out = []
for k in range(22):
    i = (i + 1) & 0xff
    j = (j + S[i]) & 0xff
    S[i], S[j] = S[j], S[i]
    t = (S[i] + S[j]) & 0xff
    ans = cipher[k] ^ S[t] ^ dead[k & 3]
    ans = rol(rol(rol(rol(ans, 5) ^ 0xDE, 4) ^ 0xAD, 3) ^ 0xBE ^ 0xFB, 3)
    out.append(ans)
print(bytes(out))
```

> 说明：上面的 Python 版按 x_fanshanng 叙述的运算顺序整理，`key` 轮次与 `dead` 索引用的是原文描述；若结果不全为可打印 ASCII，按题干所述对每个位置 0x30–0x7f 爆破即可（原文正是这么做的）。

## flag

`flag{QeMu_r3v3rs3in9_h@ck6}`（cn-sec 转载的 W&M 题解给出真 flag；`flag{dynamic_reverse}` 是诱饵）。
