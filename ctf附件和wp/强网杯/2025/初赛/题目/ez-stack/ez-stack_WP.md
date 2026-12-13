---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: ez-stack
方向: Pwn
来源: https://github.com/CTF-Archives/2025-qwbs9-quals, https://iyheart.github.io/2025/11/26/CTFblog/write_up系列blog/2025年/2025-强网杯S9-wp
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# ez-stack / Pwn

## 题面
> 风水之意不在堆，在乎栈之中也~
> nc 47.105.116.238 9999

## 附件
`attachments/chall`（16,400 字节）、`ld-linux-x86-64.so.2`、`libc.so.6`、Dockerfile、`start.sh`。

## 分析
**公开题解未检索到可用的完整内容。**

已知：
- 题面「不在堆，在乎栈之中」明确是**纯栈题**；
- iyheart 的 WP 里本题有「分析 / 调试 / EXP」三个小标题，但**正文内容为空**（未写）；
- 附件给了 `ld-linux` + `libc.so.6`，说明需要指定 loader 跑，且可能需要栈迁移/`ret2dl`。

## 待补
- 用 `checksec` 看保护（预计 PIE + Canary + NX）；
- 找栈溢出点与可用的 leak（`puts`/`printf`）；
- 若给了 ld 说明题目可能用非默认加载地址，注意 `environ` 与 `stack pivot`。

## 备注
- 本题初赛分值榜第 2（385 分，nese.team 统计），高分说明它并不「ez」；公开 WP 缺失是本次整理最大的缺口之一。
