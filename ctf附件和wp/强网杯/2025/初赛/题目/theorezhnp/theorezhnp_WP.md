---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: theorezhnp
方向: Crypto
来源: https://github.com/CTF-Archives/2025-qwbs9-quals
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# theorezhnp / Crypto

## 题面
> `babyDH2` in AliCTF2024 is easy for u, but now? can you do more?
> nc 47.105.112.224 11421.

出题人明确说这是 AliCTF2024 `babyDH2` 的加强版。靶机 `47.105.112.224:11421` 已在赛后关闭。

## 分析
**公开题解未检索到。**

已知线索：
- 附件 `server.py` 1,782 字节（已落地到 `attachments	heorezhnp_2ca30345b20024baf4aa65470a9279ed.zip`）；
- 题目名 `theorezhnp` 是 `theorem` 的变体拼写，配合「DH」指向 Diffie-Hellman 类协议；
- `babyDH2` 原题（AliCTF2024）的打法是协议层缺陷，本题是「can you do more?」——通常意味着原缺陷被补上后需要更强的数论/格技巧。

## 待补
- 读 `server.py` 定位协议的代数结构；
- 与 AliCTF2024 `babyDH2` 的公开 WP 对比，找出加强点；
- 靶机已关，只能本地跑 `server.py` 复现。
