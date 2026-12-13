---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: Time_Capsule
方向: 逆向工程
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# Time_Capsule · 长城杯 2024 决赛

## 题面

决赛逆向赛道。附件 `re-Time_Capsule.zip`（3,687,150 B）是**套娃包**：

```
re-Time_Capsule.zip          # 外层
├── Time_Capsule.zip         # 内层，题目本体
└── upx.zip                  # UPX 工具包（说明本题需要脱 UPX 壳）
```

赛方直接把 `upx.zip` 一起给，等于明示：**内层程序是 UPX 加壳的**。

## 分析方向

1. 解外层 → 得 `Time_Capsule.zip` 与 `upx.zip`。
2. `upx.zip` 解出 `upx.exe`（Windows）或 `upx`（Linux），按宿主平台选。
3. 内层 `Time_Capsule` 先 `upx -d Time_Capsule` 脱壳；若版本不匹配报 `CantUnpackException`，改用 `upx -d --force` 或手工脱（OD/x64dbg 跟到 OEP，Scylla dump + 修复 IAT）。
4. 脱壳后 IDA 分析。题名 `Time_Capsule`（时间胶囊）暗示校验与**时间**相关：可能是 `time(NULL)` 参与运算、或用当前时间戳做密钥。这类题必须在调试时**改系统时间或用调试器改 `time()` 返回值**才能走到正确分支。

## 状态

`完整度: 仅题目描述` —— 附件真实（3,687,150 B，2 entry，`testzip()` 通过），公开渠道无本题题解。

## 参考

- 附件本体：`attachments/re-Time_Capsule.zip`
