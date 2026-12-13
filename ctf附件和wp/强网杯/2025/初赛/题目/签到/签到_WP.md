---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: 签到
方向: Misc
来源: https://github.com/CTF-Archives/2025-qwbs9-quals, https://blog.xmcve.com/2025/10/20/强网杯S9-Polaris战队Writeup/
抓取时间: 2026-12-13
完整度: 完整
---

# 签到 / Misc

## 题面
题目给出两个操作：`cat readme.txt` 输出参赛须知四条，`cat flag` 输出 flag。属于开赛签到题，环境里直接可见。

## 分析
无技术点。Polaris 战队 WP 里把这一题的过程记为：登录比赛平台 → 进入 Misc 分类 → 打开「签到」→ 环境内执行 `cat readme.txt` 阅读须知 → `cat flag` 取 flag。

## 解题步骤
1. 进入题目容器/靶机。
2. `cat readme.txt`：确认参赛纪律（禁止串通、需保留 AI 对话记录、WP 需附完整脚本与 flag 截图）。
3. `cat flag`：得到 flag。

## flag
```
flag{我已阅读参赛须知，并遵守比赛规则。}
```

## 备注
该 flag 文本与须知第 4 条呼应，多份战队 WP（Polaris、W&M）记录一致。
