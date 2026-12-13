---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: CrackMe
方向: 逆向工程
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# CrackMe · 长城杯 2024 决赛

## 题面

决赛逆向赛道。附件 `re-CrackMe.zip`（15,552 B）内为单个文件 `CrackMe`。

## 附件

```
re-CrackMe.zip
└── CrackMe         # 未给出扩展名，需自行 file/Detect-It-Easy 判断
```

## 分析方向

CrackMe 类题的标准路径：

1. `file CrackMe` + `checksec`（Linux）或 Detect-It-Easy（Windows）确认架构与保护。
2. `strings -a` 找提示串、错误串，定位校验分支。
3. IDA 从校验串的交叉引用回溯到 `main`。
4. 若为 VM/魔改算法，先识别解释器循环（取 opcode → switch → 派发），再 dump 字节码写模拟器。

## 状态

`完整度: 仅题目描述` —— 附件真实存在且 `zipfile` 校验通过，但公开渠道**没有本题的独立题解**。检索过的：`长城杯 CrackMe writeup`、`2025 CCB final CrackMe`、`re-CrackMe 长城杯`，均无结果。

## 参考

- 附件本体：`attachments/re-CrackMe.zip`（15,552 B，1 entry）
