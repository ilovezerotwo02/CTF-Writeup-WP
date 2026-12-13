---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: static
方向: Web
来源: https://nese.team/awards/2025, https://mp.weixin.qq.com/s/R5mfAAhwjO1-IvELqP-AKg, https://github.com/CTF-Archives/2025-qwbs9-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# static / AWDU · Web

> **注意**：线下赛官方未公开正式题面文本，**公开题解亦未检索到**。
> 以下内容仅为可核对的事实，不含任何推测性的解题步骤。

## 已知事实

- 方向：**Web**，赛制为 **AWDU**（Attack With Defence Ultra，攻防对抗）。
- 线下赛（决赛）**分值榜第 2 名**，得分 **65.92**（来源：nese.team 2025 奖项页，官方公众号原文 https://mp.weixin.qq.com/s/R5mfAAhwjO1-IvELqP-AKg ）。
- 同榜前 5：1 somebox(pwn) 154.57 · 2 static(web) 65.92 · 3 ruoyi(web) 30.24 · 4 csnote(pwn) 26.44 · 5 fox(web) 20.24。
- 题名小写 `static`，与「静态资源 / 静态文件服务」语义相关的可能性存在，但无公开材料可证实题目具体形态。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 公开题解未检索到

检索记录（截至 2026-12-13）：

| 检索式 | 引擎 | 结果 |
| --- | --- | --- |
| `强网杯 S9 决赛 static web writeup` | Keenable/多引擎 | 未命中本题，仅返回 MyDraft / somebox / TrustSQL / Polaris 等其它题 |
| `qwb2025 final static MiniFlask writeup` | Keenable | 未命中 |
| `强网杯 S9 线下赛 static 题解` | 多引擎 | 未命中 |
| `platform_search(github, "强网杯 S9 决赛 static web")` | GitHub | 无结果 |
| `CTF-Archives/2025-qwbs9-final` 仓库 | GitHub | 只有 README，无题目说明、无附件 |

**重要排除**：`sakuraraindrop.github.io`《强网杯S9-web》一文里出现的 `STATIC_DIR`、`MiniFlask`、`_static_response(path)`、`@app.get("/static/app.js")` 等代码，经核对属于**初赛（线上赛）CeleRace 题**的 `src/app.py`，**不是**决赛 `static` 题。搜索命中该页时不可当作本题题解。

## flag

> 无公开材料。不下结论。

## 备注

- 官方赛后未发布本题 writeup；CTF-Archives 未收录本题。
- 如需补齐，可行途径：向参赛队（suansuan、R1ckyZ 等解出者）索取复盘，或等待官方题解发布。
