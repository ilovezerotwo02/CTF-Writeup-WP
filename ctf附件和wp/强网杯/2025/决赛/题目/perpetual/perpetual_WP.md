---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: perpetual
方向: Blockchain
来源: https://nvme0n1p.dev/posts/2025-qwb-final, https://github.com/CTF-Archives/2025-qwbs9-final
抓取时间: 2026-12-13
完整度: 摘要
---

# perpetual / RW · Blockchain（Solana）

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（「溴化锂的笔记本」）还原的信息。

## 题目形态

- Real World 方向，目标是一套部署在 Solana 上的 **perpetuals**（永续合约）协议实例。
- 该协议代码来自开源仓库 **solana-labs/perpetuals**（仓库现已 archive）。
- 选手需在给定 RPC / 前端入口下，构造交易把协议资金套出（原文表述为「背包套利」）。
- 现场给出了 `metrics` 端点用于观测协议状态：`http://<host>:8080/metrics`。

## 目标

利用协议实现中的缺陷，反复调用 swap，使两个 custody 的余额失衡并被套利者抽走。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 分析

### 1. 漏洞定位

公开题解作者用 **codex** 直接对 `solana-labs/perpetuals` 源码做审计，找到了价格校验环节的缺陷：协议允许以「自定义 oracle 价格」提交价格更新指令（`IX_SET_CUSTOM_ORACLE_PRICE`），但对其**签名者校验**不充分，导致攻击者可以伪造一条"管理员已授权"的指令，把 custody 的价格改成任意值，再用 `IX_SWAP` 在虚高/虚低的价格上双向套利。

技术要点是 Solana 的 **instruction introspection**：程序内部会用「当前指令在交易中的 index」去反查同一笔交易里的另一条指令（`real_ix`），从而相信那条指令存在且被正确签名。作者的做法是：

1. 用 `forge_ed25519_pair()` 生成一对伪造的 ed25519 密钥/签名对，把 `fake_ix` 的 program 内偏移 `index = 1` 指向 `real_ix`；
2. 让 `fake_data` 里的字段伪装成合法的管理员授权（`struct.pack_into("<H", fake_data, 14, 1)`、`fake_data[16:48] = admin_pubkey_bytes` 等）；
3. 程序 introspect 到 `real_ix` 就认为授权成立，实际 `real_ix` 是我们自己的 `IX_SET_CUSTOM_ORACLE_PRICE`。

### 2. 关键常量

```python
program_id = Pubkey.from_string("Bmr31xzZYYVUdoHmAJL1DAp2anaitW8Tw9YfASS94MKJ")
IX_SET_CUSTOM_ORACLE_PRICE = bytes([0xef, 0x2b, 0x41, 0x94, 0xe1, 0x85, 0x6d, 0x9c])
IX_SWAP                    = bytes([0xf8, 0xc6, 0x9e, 0x91, 0xe1, 0x75, 0x87, 0xc8])
```

PDA 推导：

```python
perp_pda, _ = Pubkey.find_program_address([b"perpetuals"], program_id)
transfer_auth, _ = Pubkey.find_program_address([b"transfer_authority", ...], program_id)
```

### 3. 套利循环

`metrics` 里的 `custody1` / `custody2` / `aum` 三个指标可以实时读回协议状态：

```
GET http://<host>:8080/metrics
```

`serialize_params` 负责拼 `custody + price + expo + conf + ema + publish_time`；`expo`（价格指数）在 -3 / -5 / -6 / -7 之间切换，用极端 expo 把某一边的价格推到极值，`a2b`（A→B）与 `b2a`（B→A）两个方向交替调用，每次 swap 都把差额留在自己账户里。

## 脚本

`exp.py` 即公开题解的完整利用脚本，依赖 `pwn`（`from pwn import *` 仅用于日志/`flat`）、`solders.pubkey.Pubkey`、`urllib.request`、`json`、`struct`、`sys`、`time`。

## flag

> Real World 题，判定标准是链上收益 / 指定指标达标，无 CTF flag。

## 备注

- 出处：https://nvme0n1p.dev/posts/2025-qwb-final （「溴化锂的笔记本」《2025强网杯 题解》，2025-11-23）。
- 作者原话：「找 solana-labs/perpetuals 的 0day（仓库已 archive），用 codex 找到漏洞，脚本调利用 + 背包套利」。
- 本题线下赛未进入分值榜前 5。
