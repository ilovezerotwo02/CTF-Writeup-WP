---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: hillr
方向: 逆向工程
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# hillr · 长城杯 2024 决赛

## 题面

决赛逆向赛道。附件 `re-hillr.zip`（109,213 B）内含 `hillr.exe`。

## 附件

```
re-hillr.zip
└── hillr.exe       # Windows PE
```

## 分析方向

题名 `hillr` 指向 **Hill cipher（希尔密码）**。典型实现是把输入按 n 个字符分组，与 n×n 密钥矩阵相乘（mod 26 或 mod 256），再比对密文。

1. IDA/Ghidra 载入 `hillr.exe`，找 `scanf`/`cin`/`ReadConsole` 的输入点。
2. 定位矩阵乘法循环（`for i / for j / for k` 三层嵌套，内层 `acc += key[i][k] * in[k][j]`）。
3. 提取密钥矩阵与目标密文，求矩阵逆（mod 26 需先确认 det 与 26 互素），反解明文。
4. 若为模 256，则用 `gmpy2.invert(det, 256)`。

## 状态

`完整度: 仅题目描述` —— 附件真实（109,213 B，1 entry），公开渠道无本题题解。

## 参考

- 附件本体：`attachments/re-hillr.zip`
