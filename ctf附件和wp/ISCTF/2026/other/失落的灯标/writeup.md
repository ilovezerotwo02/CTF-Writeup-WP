# ISCTF 2026 — Other（OSINT 1）「失落的灯标」Writeup

## Flag

```
ISCTF{KLEIN_CURACAO_16054}
```

> 备选：如果平台要的是英国海军部编号，则为 `ISCTF{KLEIN_CURACAO_J6399}`。题面说的「官方航标信息」最常对应美国 NGA《List of Lights》（Pub. 110）编号，所以优先提交 16054。

## 线索整理

| 线索 | 含义 |
|---|---|
| 成组白色闪光，每组 2 次 | `Fl(2) W` |
| 周期约四分之一分钟 | 15 s → `Fl(2) W 15s` |
| 浅色圆形塔身，下部砖石 | 圆柱形砌体塔 |
| 加勒比海 | 搜索范围 |
| 照片 | 褪色的粉红/红色抹灰墙、残破台阶 → 废弃的看守人房屋 |

## 调查

1. 在加勒比各岛灯塔列表里找 `Fl(2) W 15s`。荷属加勒比（库拉索 / 阿鲁巴 / 博奈尔）的灯塔里只有一座符合：

   **Klein Curaçao Lighthouse**（小库拉索岛）
   - 特征：`Fl (2) W 15s`
   - 位置：11°59′23″N, 68°38′35″W
   - 塔：圆柱形砌体塔，白塔红灯笼，1879 年重建、1913 年再次点亮
   - NGA 编号：**16054**；Admiralty 编号：**J6399**；ARLHS：NEA-006

2. 照片对照：小库拉索灯塔以「褪色的珊瑚粉色」看守人房屋著称，房屋已成废墟、连着塔身。照片里粉红抹灰剥落的墙和台阶正是这组废弃建筑。

3. 名称处理：`Curaçao` 去掉变音符号 → `CURACAO`，空格换下划线，没有方位后缀需要去掉。

## 参考

- [List of lighthouses in Curaçao](https://en.wikipedia.org/wiki/List_of_lighthouses_in_Cura%C3%A7ao)
- [Klein Curaçao](https://en.wikipedia.org/wiki/Klein_Cura%C3%A7ao)
- [Lighthouses of the Netherlands Antilles (ibiblio)](https://www.ibiblio.org/lighthouse/ant.htm)
- [Klein Curacao Lighthouse – Accidentally Wes Anderson](https://accidentallywesanderson.com/places/klein-curacao-lighthouse)
