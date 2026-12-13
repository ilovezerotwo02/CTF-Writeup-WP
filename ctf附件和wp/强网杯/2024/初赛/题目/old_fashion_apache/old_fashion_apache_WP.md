---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: old_fashion_apache
方向: Pwn
来源: https://github.com/CTF-Archives/2024-qwbs8
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# old_fashion_apache（Pwn · 强网杯 2024 初赛）

## 题面

> 对外只开放赛题环境映射的一个端口

## 分析

附件 `old_fashion_apache_…zip`（9.96MB）里是一个完整的 **Apache httpd 源码树**（`Old_Fashion_Apache/apache/include/*.h` 等）加 `run.sh`。题面只有一句：「对外只开放赛题环境映射的一个端口」。

结合附件形态，题目方向是**在给定的 Apache 源码上挖漏洞**：源码树就是审计对象，`run.sh` 是启动脚本（编译并跑起来，只暴露一个端口）。

> 说明：公开题解未检索到。多方检索（`强网杯 2024 writeup`、`第八届强网杯 题解`、`qwb 2024 wp`、`强网杯 S8 writeup`、`old_fashion_apache writeup`）均只返回词典页与本题仓库 README，没有任何队伍发表过该题的题解，因此本页只保留题面与附件说明。


### 可自行开展的审计入口

- 先 `git log`/`diff` 对比上游 Apache 版本，找出被改动的文件（源码树里带 `.h` 与源码，`run.sh` 有编译参数）；
- 关注 `modules/` 下的解析器与 `server/protocol.c` 的请求行处理；
- 端口单一 ⇒ 只能打 HTTP 层，重点看请求头解析、`mod_*` 的边界检查。

## flag

公开题解未检索到，flag 未知。
