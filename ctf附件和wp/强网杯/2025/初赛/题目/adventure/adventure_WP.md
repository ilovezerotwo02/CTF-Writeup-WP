---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: adventure
方向: Pwn
来源: https://blog.xmcve.com/2025/10/20/强网杯S9-Polaris战队Writeup/, https://cn-sec.com/archives/4597169.html
抓取时间: 2026-12-13
完整度: 完整
---

# adventure / Pwn

## 题面
无题面。C++ 写的文字冒险（shop / inv / attack / search 指令）。

## 分析

### 1. 两个漏洞

**漏洞 A：整数溢出白嫖商品**
`shop` 里买商品时，数量输入没有上限校验，`price * count` 会整数溢出：
- 4 号商品（炸弹）`stock * price` 溢出后价格为 0/负数 → 免费拿到大量炸弹；
- 有了炸弹就能屠龙。

**漏洞 B：戒指（Ring）描述 strcpy 堆溢出**
屠龙后会赠送 `Paralysis Ring`，使用戒指时改名/改描述走到 `strcpy`，目标缓冲区是一个堆上的结构体；由于长度不限，可以**覆盖 ring 描述结构体里的指针**（name/description 指针），从而：
1. 先把 name 填满，让 description 输出泄漏出堆地址/程序地址（读原指针）；
2. 再改写 description 指针 → 任意地址写。

### 2. 关键操作序列（SAINTSEC / Polaris）
1. 买 4 号商品 `8500600` 个（触发整数溢出，几乎不花钱）；
2. 买 7 号、10 号；
3. 连续攻击 → 屠龙；
4. 卖戒指（数量变成 999，可无限复用）；再买回 1 个，反复「使用」触发 strcpy 溢出；
5. `name = b"A" * 0x3f`，读 description 得到 `heap_base = u64(recv(5).ljust(8, b"\x00")) * 0x1000`；
6. 改写 description 指针到 `heap_base + 0x6c0`，读得 PIE 基址 `pie = u64(recv(6).ljust(8, b"\x00")) - 0x1FFBF`；
7. 再改 description 指针到 `pie + 0x37080`（GOT 区），读得 libc 基址 `libc.address = u64(recv(6).ljust(8, b"\x00")) - 0x46c370 - 0x1B7000`；
8. 改 `_IO_list_all` 指向堆上的伪造 `_IO_FILE`（`p64(libc.sym['_IO_list_all'])[:-2]` 只写低 6 字节）；
9. 伪造 `_IO_FILE`：vtable 改成 `_IO_wfile_jumps - 0x40`，`_wide_data` 处放 `setcontext + 61`；
10. `setcontext` 恢复寄存器 → 栈迁移到 `heap_base + 0x25d0 + 0x200` 执行 ORW ROP。

### 3. 为什么用 house of apple
程序是 C++，`std::string` 在输入超长时会申请足够大的 chunk，因此可以**在堆上放一整份伪造的 `_IO_FILE`**（大小由输入长度控制）。配合 `_IO_wfile_jumps` 与 `setcontext+61`，走 **house of apple 2** 拿控制流。

### 4. 泄漏细节
- 堆地址：栈上有堆指针，`printf` 时 `rsp` 的位置让它成为第 9 个参数 → `%9$p`（同 flag-market 的坑）；
- PIE：`0x1FFBF` 偏移对应 ring 结构体里的一个虚表/函数指针。

## 脚本
`exp.py`（完整利用链）。

## flag
公开题解未给出 flag 明文（SAINTSEC 给的是完整 exp，未贴回显）。

## 备注
- Polaris 对本题的技术要点概括为「4 号商品 stock*price 整数溢出 → 魔戒后门写 + strcpy 堆溢出 → 卖戒指变 999 个可复用 → 泄 environ 栈迁移 ORW」，与 SAINTSEC 的 exp 一致。
- 本题是本场「最像游戏」的题，但漏洞是教科书级的整数溢出 + 堆溢出。
