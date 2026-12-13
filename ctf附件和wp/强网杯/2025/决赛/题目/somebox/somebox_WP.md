---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: somebox
方向: Pwn
来源: https://github.com/TLD1027/QWB2025-somebox, https://xia0ji233.pro/2025/11/26/qwb2025_final/, https://cn-sec.com/archives/4720078.html, https://cn-sec.com/archives/4797364.html, https://nese.team/awards/2025
抓取时间: 2026-12-13
完整度: 完整
---

# somebox / AWDU · Pwn

> **注意**：线下赛官方未公开正式题面文本（CTF-Archives 的 `2025-qwbs9-final` 仓库只有网盘说明）。以下为据赛题附件与出题人官方题解仓库还原的题目设定。

## 题目设定（出题人自述，`github.com/TLD1027/QWB2025-somebox`）

本题是 pwn 与 crypto 结合的沙箱逃逸题，用 Rust 编写，主要逻辑分 5 步：

1. 使用流密码加密所有的输入输出；
2. 解密被加密的 `/config/config.enc`（`decode.rs` 源码已给出），提取沙箱配置文件 `/tmp/box_conifg`；
3. 侧信道攻击登录密码，获取 `Admin` 权限；
4. 进入 `shellcode` 功能执行；
5. 打印沙箱配置文件。

编译时去除了符号表。出题人说明：`GPT-5.1-codex` 与 `Gemini 3 Pro` 已能自动完成流密码明文攻击、侧信道、配置解密部分，故官方题解只讲 pwn 部分。

## 沙箱规则

`check` 函数对 shellcode 每 3 个连续字节做一次模拟游戏测试。游戏设定：3 个玩家 HP = 255 + ByteValue、攻击力 5；Boss HP = 三个玩家 HP 之和、攻击力 5；回合制随机选一个存活玩家互相扣 5 血。若所有玩家死亡且 Boss 存活则 `game` 返回 false，shellcode 被随机 XOR 破坏。

`sandbox()` 中：`close(0)`；禁止 `execve`/`execveat`/`mprotect`；从 `/tmp/box_config` 读取配置动态禁止额外 syscall（初始为 `open`、`read`、`open`）；**允许 `openat`**。跳转前除 `rax` 外通用寄存器清零。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 分析

### 1. 三个技术关卡
- **流密码**：所有 stdin/stdout 都被加密，先要还原明文协议才能交互。出题人直接给出 `decode.rs`（见 `attachments/` 若已下载），可离线解 `/config/config.enc` 拿到沙箱配置。
- **侧信道登录**：admin 密码逐字节比较，正确字符会 `sleep 5ms`，可据此逐字节爆破。xia0ji233 给出的做法即「正确字符 sleep 5ms」的计时爆破。
- **LCG 密钥恢复**：加密用的流式密钥满足 `a[n] = k*a[n-1] + b (mod 2^64)`，结构体 `struct encryptData{__int64 k[4]; b[4]; key[4]; idx;}`，加密函数在 `sub_1FA20`，主逻辑 `sub_1AB40`。已知若干组连续密钥即可反解 `k, b`。

### 2. LCG 参数恢复
两式相减消去 `b`：`dy = k*dx (mod 2^64)`。`dx` 为奇数时可直接求逆；否则先约掉公因子 `2^t` 再求逆（脚本 `find_k_b_from_sequence` 见下）。`mix`/`inverse_mix` 是 xor-shift + `rol64 7` + 高低 32 位互换的组合，可逆。

### 3. shellcode 校验的数学漏洞
出题人的不变性分析：设三个玩家血量 `5x+a, 5y+b, 5z+c`（`a,b,c <= 5`），Boss 血量 `5(x+y+z) + (a+b+c)`。三人全死需要 `x+y+z` 回合，此时 Boss 剩 `a+b+c`，要让它存活需 `a+b+c >= 5`。所以通过检测的等价条件就是：

```
(b1 % 5) + (b2 % 5) + (b3 % 5) < 5      # 对任意连续 3 字节
```

这个条件很容易在写 shellcode 时用填充字节（单字节 `0x66` = `fs` 前缀）满足。

### 4. 寄存器受限下的 shellcode 编写
跳转前 `rax` 之外全部清零，但**浮点寄存器与 `fs` 段寄存器没被清**。于是：

- 用 `movq rsp, xmm0` 恢复一个栈指针（xmm0 里残留着 mmap 地址相关值）；
- 用 `xchg rsp, fs:[rbx]` 取 `fs` 里的 TLS 指针；
- 单字节填充统一用 `0x66`（`fs` 前缀），天然满足 `%5` 校验；
- 需要写字符串时，先把字符值 `push`/`pop rbx`，再 8 次 `shl ecx,1` 加 `add cl,bl` 拼出字节（`set_bit`）。

### 5. 初始沙箱的读文件路径
只允许 `openat`，禁止 `read`/`mmap`。出题人的做法：`openat` + `sendfile`（`rax=40`）直接内核态拷贝到 stdout。

## 利用步骤

1. 解流密码，还原交互协议（`decode.rs`）。
2. 侧信道爆破 admin 密码，拿到 Admin 权限。
3. 进入 shellcode 功能，用 `set_bit` / `set_str` / `set_rax_syscall` 拼出满足 `%5` 约束的 shellcode。
4. 第一版：`openat(-100, "/flag", 0, 0)` → `sendfile(1, fd, NULL, 0xff)`。
5. 沙箱按 `/tmp/box_config` 动态禁 syscall 后，改用 `copy_file_range`（`rax=326`）把 `/flag` 内容写进 `/tmp/box_config`（题目自己提供读该文件的接口），从而绕过 read 类系统调用被封。
6. 按远程泄露的沙箱配置每轮重新拼接 shellcode 并 patch 自己的沙箱规则（本题设计为对抗性赛制）。

## 脚本

| 文件 | 作用 |
|---|---|
| `find_k_b.py` | 从已知密钥序列恢复 LCG 参数 `k, b` |
| `mix.py` | `mix` / `inverse_mix` 实现 |
| `shellcode.py` | 满足 `%5` 检测的 shellcode 构造（openat+sendfile / copy_file_range 两版） |

关键公式（来自 xia0ji233 与官方题解）：

```python
# a[n] = k*a[n-1] + b  (mod 2**64)
# dy = k*dx (mod 2**64)
def recover_k(dx, dy):
    t = (dx & -dx).bit_length() - 1          # 2 的因子个数
    m = 1 << (64 - t)
    return ((dy >> t) * pow(dx >> t, -1, m)) % m
```

## flag

> 线下赛题，公开题解未给出完整 flag 原文（比赛中提交，赛题环境已下线）。

## 备注

- 出题人官方题解仓库：`https://github.com/TLD1027/QWB2025-somebox`（本机已下载 `README.md` 与 `decode.rs`）。
- 山警网络空间安全实验室的 WP 中此题标注「rust 纯恶心，通宵逆了一晚上没逆完」「远程沙盒有问题，解题脚本需要长时间爆破，暂不公布」。
- 本题是线下赛分值最高的一题（154.57 分）。
