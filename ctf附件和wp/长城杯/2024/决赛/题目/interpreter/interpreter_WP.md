---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: interpreter
方向: PWN
来源: https://yxfzedu.com/article/12994
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# interpreter · 长城杯 2024 决赛

## 题面

决赛 PWN 赛道题。公开材料仅见 yxfzedu 的速览记录，标为「堆溢出构造」。

## 技术要点

题目形态为**堆溢出**：需要在 IDA 里定位到解析器（interpreter）对输入的处理路径，找到写入长度超过分配长度的位置，构造 chunk 重叠或 top chunk 攻击。

## 状态

`完整度: 仅题目描述` —— 官方 Release 的 10 个 asset 里**没有**本题（`pwn-ez_orw.zip`、`pwn-tiny_console.zip` 之外的 PWN 只有这两题），仓库根目录也只有 `README.md` 与 `whoami`。

检索过的路径（均无结果）：
- `CTF-Archives/2025-ccb-final` releases：10 个 asset 已全部列出，无 interpreter
- 多引擎检索「长城杯 interpreter 堆溢出」「2025 CCB final interpreter writeup」：无独立题解
- `yxfzedu.com`：站点 443 端口拒连（`WinError 10061`），只能引用已缓存的技术要点

## 参考

- yxfzedu《2025 长城杯总决赛题解》 <https://yxfzedu.com/article/12994>（仅题名与「堆溢出构造」一句）
