---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: sockserver
方向: Pwn
来源: https://blog.xmcve.com/2025/10/20/强网杯S9-Polaris战队Writeup/, https://blog.wm-team.cn/index.php/archives/87/
抓取时间: 2026-12-13
完整度: 摘要
---

# sockserver / Pwn

## 题面
> 头甲胸挂背包，刘涛！！！题来！！！

Hint: 平台环境 libc 基地址和选手用 docker 自行搭建出来的可能会在页地址上存在微小误差（小于 0x10 页），选手可尝试修改下去打平台环境。

## 分析

### 1. 结构
附件含 `sockserver`（18,832 字节）、`webserver.py`、`web/index.html`。程序实现一个 SOCKS 代理服务端；有一条 web 侧入口（`webserver.py` 用 Flask 提供服务、`index.html` 是前端），题目要求从 web/网络侧打到二进制。

### 2. 漏洞与利用路线
两份公开 WP 都归纳到同一个核心难点：**没有 libc**，且栈上可用的 gadget 有限。

- **W&M**：用 **ret2dlresolve**（`ret2dl`），伪造 `link_map` 完成 `system` 解析；
- **Polaris**：同为 ret2dl 路线（伪造 `link_map` + `Elf64_Sym`/`Elf64_Rela`，让动态链接器自己去解析 `system`）。

ret2dl 的关键步骤：
1. 先泄露一个 PIE 地址（写 `read` 的返回长度或 `write` 输出）；
2. 把伪造的 `Elf64_Sym` / `Elf64_Rela` / 字符串 `"system"` 布置到可写段（`.bss`）；
3. 栈上布置 `plt0`（`push link_map; jmp resolver`）的调用序列，并把 `reloc_index` 指向伪造的 rela；
4. 触发后动态链接器解析出 `system`，`rdi` 指向 `/bin/sh`。

### 3. Hint 的含义
Hint 明说「平台 libc 基址与你本地 docker 搭的会差小于 0x10 页（即 < 0x10000 字节）」—— 说明平台用的 libc 与赛题给的 docker 镜像 libc 版本略有不同（同一个 libc 的小版本/编译差异），导致 `system` 等符号偏移差几个页。**打远程时要对 libc 基址做小范围爆破**（每次试偏移 +/- 若干页）。

### 4. 具体细节
W&M 与 Polaris 都只给到「ret2dl 伪造 link_map」这一层，**未贴完整 exp 代码**。

## 脚本
无完整 exp（公开 WP 未提供）。可参考通用 ret2dlresolve 模板：
```python
# 伪代码骨架
dlresolve = Ret2dlresolvePayload(elf, symbol="system", args=["/bin/sh"])
rop.read(0, dlresolve.data_addr)
rop.ret2dlresolve(dlresolve)
```

## flag
公开题解未给出 flag 明文。

## 备注
- 本题初赛分值榜第 4（348 分，nese.team 统计）。
- `webserver.py`（2,509 字节）与 `web/index.html`（14,451 字节）已落地，可本地起服务复现入口。
