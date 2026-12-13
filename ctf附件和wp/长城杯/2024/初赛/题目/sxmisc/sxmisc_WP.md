---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: sxmisc
方向: 威胁检测与流量分析
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、附件 sxmisc.zip
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# sxmisc · 长城杯 2024 初赛

## 题面

> 无

解出 1 队 / 分值 300。官方题面原文只有一个字「无」—— 题目完全靠附件自解释。附件 `sxmisc.zip`（29,265,493 B，全场最大附件之一）已落盘。

## 分析方向

29 MB 的 misc 包 + 官方题面「无」，这类题通常是**取证/隐写大礼包**：给一个磁盘镜像、内存 dump 或大量杂项文件，让选手自己找线索。通行路径：

1. 解压后先 `find . -type f | head -50`、`du -ah | sort -rh | head` 看文件树与最大文件。
2. 对每个文件 `file` 判类型，重点找：磁盘镜像（`.img`/`.raw`/`.E01`）、内存 dump、pcap、压缩包、图片、文档。
3. 磁盘镜像用 `binwalk` / ` foremost` 分离，或挂载（`mount -o loop`）后用 `fls`/`icat`（The Sleuth Kit）看删除文件。
4. 内存 dump 用 `volatility3`：`vol -f mem.raw windows.info` → `pslist` → `filescan` → `dumpfiles` → `netscan`。
5. 图片跑 `exiftool`、`zsteg`、`steghide`；压缩包试常见密码（`infected`、题名、赛事名）。
6. 搜 flag 正则：`grep -rEa 'flag\{[^\}]+\}' .`、`strings -a | grep -i flag`。

## 状态

`完整度: 仅题目描述` —— 官方题面就是「无」，29 MB 附件已落盘，但未检索到公开题解（仅 1 队解出）。不臆造 flag 或文件内容结论。
