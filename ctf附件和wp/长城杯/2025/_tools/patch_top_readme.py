# -*- coding: utf-8 -*-
import io
p = r'D:\桌面\wp\长城杯\2025\README.md'
t = io.open(p, encoding='utf-8').read()

# 1) 在索引表后补一行 B 线
old = '合计题目 **55 项**，WP 完整 31 / 摘要 5 / 仅题目描述 19。'
new = ('合计 A 线题目 **55 项**，WP 完整 31 / 摘要 5 / 仅题目描述 19。\n\n'
       '另有一个**不属于本 A 线赛季**的目录：\n\n'
       '| 目录 | 内容 | 说明 |\n'
       '|---|---|---|\n'
       '| [`B线-第五届京津冀蒙\\`](B线-第五届京津冀蒙/README.md) | 第五届「长城杯」京津冀蒙初赛 5 题（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1），WP 完整 5/5，附件 4 图 1.17 MB | **B 线，与 CISCN 独立**。因源文件 `第五届长城杯.md` 放在 `长城杯\\2025\\` 下而就地归档，单独成目录以免与 A 线第三届初赛 32 题混淆 |')
assert old in t, 'idx'
t = t.replace(old, new)

# 2) 目录结构树里补 B线
old = ('├── 决赛/\n'
       '│   ├── README.md\n')
new = ('├── B线-第五届京津冀蒙/            ← 非本 A 线赛季，见第二节\n'
       '│   ├── README.md\n'
       '│   ├── 附件汇总/                  ← 不属单题的总览截图\n'
       '│   └── 题目/<题名>/ { <题名>_题目.md, <题名>_WP.md, attachments/ }\n'
       '├── 决赛/\n'
       '│   ├── README.md\n')
assert old in t, 'tree'
t = t.replace(old, new)

# 3) 在届次辨析里补一条「本地复盘归属」
old = ('6. **哈尔滨 2026-08 办的是第三届「作品赛」决赛**')
new = ('6. **本地笔记 `第五届长城杯.md`（战队 WanTzz，排名 289）属 B 线第五届（2025-09 京津冀蒙），不是 A 线第三届初赛**。'
       '依据：其 5 题（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1）与 A 线初赛 32 题'
       '**无一重合**，方向体系（web / AI / 数据安全）也与官方六分类不同。原文件标题保留不改，内容归入 '
       '`B线-第五届京津冀蒙\\`，详见该目录 README 第一节。\n'
       '7. **哈尔滨 2026-08 办的是第三届「作品赛」决赛**')
assert old in t, 'judge'
t = t.replace(old, new)

# 4) 相邻目录表补 B线说明
old = '| `..\\2026\\` | 2026 年内发生的阶段'
new = '| `B线-第五届京津冀蒙\\` | 第五届「长城杯」京津冀蒙初赛（2025-09）5 题，非本 A 线赛季 |\n| `..\\2026\\` | 2026 年内发生的阶段'
assert old in t, 'adj'
t = t.replace(old, new)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('ok', len(t))
