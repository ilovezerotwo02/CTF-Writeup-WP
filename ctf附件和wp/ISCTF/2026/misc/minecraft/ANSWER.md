# ISCTF 2026 misc — Welcome To ISCTF2026 World（Minecraft 存档）

## 最终 flag

```
ISCTF{ConGratu1ation5_On_C0mpleting_The_Challenge_On_Your_Own}
```

长度 62，7 个下划线分词，de-leet 后为
`ISCTF{Congratulations_On_Completing_The_Challenge_On_Your_Own}`。

## 四段来源

| 段 | 内容 | 长度 | 载体 | 取证方法 |
|---|---|---|---|---|
| Part 1 | `ISCTF{ConGratu1ati` | 18 | 存档 `dimensions/minecraft/overworld/region/r.-1.-1.mca` chunk[25,31] 的命令方块（方块 -103,62,-11） | 自写 NBT 解析器逐字节 dump，`Command` 长 234 B，tellraw 组件 `{text:"ISCTF{ConGratu1ati",color:"gold",bold:1b}` |
| Part 2 | `on5_On_C0mpleting` | 17 | `assets/objects/db/db0f317f...` = `minecraft/sounds/records/dystopia.ogg` | 613.7 Hz 窄带包络 → 摩斯 → Base32：`KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH` → 25 B `Part 2: on5_On_C0mpleting` |
| Part 3 | `_The_Challenge_On_` | 18 | 同上目录 `2748a767...` = `minecraft/sounds/records/ham.ogg` | WEFAX 气象传真：1200 Hz 行同步（1002 ms/行，249 行）→ 瞬时频率映射灰度 → 传真图三行文字 |
| Part 4 | `Your_Own}` | 9 | `ISCTF.jar` 内 `assets/minecraft/texts/end.txt` | 18 个 `\u00a7` 颜色码按序拼 hex `596f75725f4f776e7d` |

## Part 3 传真图（关键，此前三段答案缺的就是这一段）

- 载波即灰度电平：同步 1200 Hz、黑 1500 Hz、灰 1900 Hz、白 2300 Hz（WEFAX 标准 four-level）。
- 行同步：`1150–1265 Hz` 带 1 ms 能量 > p98 → 250 脉冲合并成 **249 个 sync**，间隔中位数 **1002.0 ms**，直方图 `1000 ms : 246`。
- 瞬时频率：复下变频到 1800 Hz → `unwrap(angle())` → 梯度；直方图锁死在 1550 / 1901 / 2233 Hz 附近。
- 每行取 733 列（列自相关 lag=734, corr=0.9882 —— 传真纸在原图里横向重复了两次，故左右两份副本可平均降噪）。
- 重建结果三行：
  ```
  Part 3:
  _The_Chall
  enge_On_
  ```
  即 `_The_Challenge_On_`。字形已用「逐像素 ASCII + 笔画度量 + 8× 目视」三重确认：
  `Chall` 的两个 `l` 是上横杠 11 px / 竖笔 3 px / 下横杠 11 px 的衬线小写 L（不是数字 `1`），
  `On` 的 `O` 是闭合椭圆环、中段 columns 12–24 / rows 148–169 全镂空（不是带斜杠的 `0`）。

## 复现脚本（均在 `D:\桌面\笔记\src\isctf\misc\minecraft\`）

| 脚本 | 作用 |
|---|---|
| `nbt.py` / `scan_region.py` / `dump_commands.py` | 纯 Python NBT/region 解析（gz=1, zlib=2 别写反） |
| `rawcmd.py` / `p1hex.py` | Part 1 命令方块逐字节 |
| `mdec3.py` / `msweep3.py` | 摩斯解码 + 1080 组参数穷举（唯一解） |
| `enddecode.py` / `enddetail.py` | Part 4 颜色码 |
| `sstv6.py` | WEFAX 同步头检测（核心） |
| `fax7.py` / `faxfinal.py` / `lvlrender.py` / `bigrender.py` | 传真图重建与放大 |
| `strokew.py` / `met.py` | 字形笔画度量（判 l/1、O/0） |

## 已排除的伪线索（避免重复劳动）

ham 的 FSK/OOK/相位/LSB/超声 6 种编码、dystopia 第二声道与 mid/side、全频段第二段摩斯（30–200 Hz、3200–16000 Hz）、
摩斯 1080 组参数变体、命令方块隐藏字段与 LastOutput、jar 内 `sounds.json`（不存在，真身在 assets objects）、
assets 5149 objects 的 SHA-1（全通过）、两份 `zh_cn.json` 的 diff（只差两个唱片名）、poi、`icon.png` LSB 与尾随、
全部 `.dat`、chest_minecart、容器（唯一有物的是 dispenser 里 water_bucket）、18 块牌子含 back_text、
`splashes`/`credits`/`postcredits`、307 个实体、`datapacks`（空）、`file/data.zip`（不存在）、
assets 全量 5730 条目字节扫描、玩家 NBT 全树、`session.lock`（= ☃）、`level.dat` vs `_old`（仅 3 处差异）、
34 个孤儿 chunk、1062 处扇区 slack（zlib 流命中 0）、libraries+natives 44182 条目（0 命中）、
zip EOCD 尾随/extra field、地图数据（不存在）、混凝土点阵、传真图背景横条/反色层/暗灰层。

## 若平台仍判错，按可能性排序的候选

1. `ISCTF{ConGratu1ation5_On_C0mpleting_The_Challenge_On_Your_Own}`（本文件结论，62）
2. `ISCTF{ConGratulations_On_Completing_The_Challenge_On_Your_Own}`（全去 leet，62）
3. `ISCTF{ConGratu1ation5_0n_C0mpleting_The_Challenge_0n_Your_0wn}`（全 leet，62）
4. `ISCTF{Congratu1ation5_On_C0mpleting_The_Challenge_On_Your_Own}`（62）
