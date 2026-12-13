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
