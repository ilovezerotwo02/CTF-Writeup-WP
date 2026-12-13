---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: ez_orw
方向: PWN
来源: https://rocketmadev.github.io/2025/08/03/ccb.ez_orw、https://xz.aliyun.com/news/92001
抓取时间: 2026-12-13
完整度: 完整
---

# ez_orw · 长城杯 2024 决赛

## 方向

PWN

## 题目概述

ez_orw —— 决赛 PWN 赛道。程序内嵌 protobuf 描述符，需要先还原 proto 结构体，再处理 RC4 token 校验与（实际未生效的）seccomp，最终在 RWX 页执行可见字符 shellcode 拿下 execve。

## 附件

`attachments/pwn-ez_orw.zip`（4,865 B）

## 说明

本文件由官方附件与公开题解整理，详细分析见 `ez_orw_WP.md`。
