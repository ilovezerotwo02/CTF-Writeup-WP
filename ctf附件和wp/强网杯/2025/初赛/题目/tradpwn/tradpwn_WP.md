---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: tradpwn
方向: Pwn
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# tradpwn / Pwn

## 题面
> 解决了 tradre，那就再来试试 tradpwn 吧！

## 附件
- `tradpwn`（65,520 字节）：与 `tradre` 同框架的二进制；
- `libc.so.6`（2,125,328 字节）：给了 libc（与 `tradre` 不同，这题是 pwn 方向）。

## 分析
**公开题解未检索到。**

已知线索：
- 题目明确承接 `tradre`：复用「ptrace 父子进程 + int3 边界校验 + 指令流控制」这套 VM 框架（详见 `初赛\题目	radre	radre_WP.md`）；
- `tradre` 是 Reverse（求输入），`tradpwn` 是 Pwn（求 RCE）—— 说明 VM 的指令解释器里有可控的内存破坏点；
- 附件给了 libc，进一步说明利用要走 `system`/ORW 这类需要 libc 偏移的路线。

## 待补
- 用 `tradre` 的 idapython trace 脚本对 `tradpwn` 取指令流（脚本见 `tradre_WP.md`）；
- 在指令流里找越界读写（VM 的 `pstack`/`vm_stack` 边界检查缺失点）；
- 构造输入让 VM 帮你写出 ROP 链，再走 libc。
