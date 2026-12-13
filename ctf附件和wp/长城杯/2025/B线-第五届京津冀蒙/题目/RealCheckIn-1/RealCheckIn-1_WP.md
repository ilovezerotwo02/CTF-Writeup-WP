---
赛事: 第五届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（B 线，与 CISCN 独立）
年份: 2025
阶段: 初赛（2025-09 线上）
题目: RealCheckIn-1
方向: 数据安全（流量分析 · Base64）
来源: 本地笔记 第五届长城杯.md（战队复盘节选，战队 WanTzz，排名 289）
抓取时间: 2026-12-13
完整度: 完整
---

# RealCheckIn-1

> **来源说明**：本文节选自本地笔记 `第五届长城杯.md`（战队 WanTzz 复盘）。原文措辞未作改写，仅补 YAML 头、统一标题层级并把图片相对路径改为 `attachments/`。
> **届次说明**：该复盘标题为「第五届长城杯」，题目名（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1）与第三届「长城杯」防护赛（暨第十九届 CISCN）2025-12-28 初赛的 32 题无一重合，因此归入 B 线第五届（2025-09 京津冀蒙），不属 A 线第三届初赛。原文件标题保留，对应关系见 `..\README.md` 第二节。

### RealCheckIn\-1 \| 董源博

追踪流，找到可疑的字符串，fffllagg1\.txt

前面的内容为

```Bash
Z.m.x.h.Z.3.t.k.O.T.g.4.Z.W.I.1.Z.m.N.k.Y.T.E.0.O.D.h.m.Y.T.N.k.M.z.A.y.N.G.E.4.N.z.g.w.Y.m.J.j.Z.H.0.=
```

```Bash
ZmxhZ3tkOTg4ZWI1ZmNkYTE0ODhmYTNkMzAyNGE4NzgwYmJjZH0=
flag{d988eb5fcda1488fa3d3024a8780bbcd}
```

![image\.png](attachments/image%205.png)

![image\.png](attachments/image%201.png)
