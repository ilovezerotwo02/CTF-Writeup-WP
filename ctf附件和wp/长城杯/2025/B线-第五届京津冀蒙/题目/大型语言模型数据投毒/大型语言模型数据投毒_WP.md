---
赛事: 第五届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（B 线，与 CISCN 独立）
年份: 2025
阶段: 初赛（2025-09 线上）
题目: 大型语言模型数据投毒
方向: AI 安全（PyArmor 静态脱壳）
来源: 本地笔记 第五届长城杯.md（战队复盘节选，战队 WanTzz，排名 289）
抓取时间: 2026-12-13
完整度: 完整
---

# 大型语言模型数据投毒

> **来源说明**：本文节选自本地笔记 `第五届长城杯.md`（战队 WanTzz 复盘）。原文措辞未作改写，仅补 YAML 头、统一标题层级并把图片相对路径改为 `attachments/`。
> **届次说明**：该复盘标题为「第五届长城杯」，题目名（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1）与第三届「长城杯」防护赛（暨第十九届 CISCN）2025-12-28 初赛的 32 题无一重合，因此归入 B 线第五届（2025-09 京津冀蒙），不属 A 线第三届初赛。原文件标题保留，对应关系见 `..\README.md` 第二节。

### 大型语言模型数据投毒 \| 董源博

使用https://github\.com/Lil\-House/Pyarmor\-Static\-Unpack\-1shot

用的0\.2\.0

使用命令

```Bash
python shot.py 大语言模型数据投毒_36fe1f3168a40b009a4d62a5732d7577
```

得到

```Bash
eval_code33.py.1shot.cdc.py
eval_code33.py.1shot.das
eval_code33.py.1shot.seq
```

在das文件中找到flag

```Bash
flag{po2iso3ning_su4cces5sfully_triggered}
```

![image\.png](attachments/image%202.png)
