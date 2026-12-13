---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: icrypt
方向: 逆向工程
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# icrypt · 长城杯 2024 决赛

## 题面

决赛逆向赛道。附件 `re-icrypt.zip`（1,531,452 B）含两个文件：

```
re-icrypt.zip
├── flag.jpg.icrypt   # 被 icrypt 加密过的 JPEG
└── icrypt             # 加解密程序（ELF）
```

## 分析方向

这是「**给加密器 + 给密文，逆出明文**」的经典形态 —— 不需要破解算法本身，只要把 `icrypt` 的加密流程倒过来。

1. `file icrypt` / `checksec`，确认架构。
2. IDA 找 `main`，识别加密循环：常见是逐字节 XOR、或按块做 `AES`/`RC4`/自定义置换。
3. 关键点：判断加密是否**可逆**。若算法是 `out[i] = in[i] ^ key[i % n]` 之类，反向就是同一操作。
4. 若涉及**图像特有**的变换（比如只加密 JPEG 熵编码段、或按 DCT 系数块置换），必须严格对齐块边界，否则解出的图会花。
5. 反解后写回 `.jpg`，`file` 确认 magic 为 `FF D8 FF`，打开看图取 flag（flag 常压在图片上或藏在 EXIF/comment）。

**捷径**：既然给了 `icrypt` 本体，也可能存在「程序既是加密器也是解密器，靠参数切换」的设计 —— 先 `./icrypt -h` / `strings` 看有没有 decrypt 分支，有就直接用。

## 状态

`完整度: 仅题目描述` —— 附件真实（1,531,452 B，2 entry），公开渠道无本题题解。`flag.jpg.icrypt` 本体已随附件落盘，可直接复现分析。

## 参考

- 附件本体：`attachments/re-icrypt.zip`
