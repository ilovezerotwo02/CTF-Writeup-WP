# ISCTF 2026 — Misc「我的世界存档」Writeup

## Flag

```
ISCTF{ConGratu1ation5_On_C0mpleting_Your_Own}
```

由三段拼接而成，缺一不可：

| 段 | 内容 | 出处 |
|---|---|---|
| Part 1 | `ISCTF{ConGratu1ati` | 存档命令方块 `tellraw` |
| Part 2 | `on5_On_C0mpleting` | `dystopia.ogg` 613.7 Hz 摩斯 → Base32 |
| Part 3 | `Your_Own}` | `ISCTF.jar` 内 `assets/minecraft/texts/end.txt` 的 `§` 颜色码 |

- Part1 尾 `ati` + Part2 头 `on5` → `ation5`，是 `Congratulations` 的 leet 写法，**无缝直连**。
- Part2 尾 `C0mpleting` 与 Part3 头 `Your` 是两个独立单词，中间**补一个下划线**（`C0mpleting_Your`）。

---

## 0. 题面与初步侦察

附件 `ISCTF.zip`（558,034,136 B）是一个完整的 Minecraft 整合启动包：

```
.minecraft/saves/ISCTF/                 ← 存档本体
.minecraft/versions/ISCTF/ISCTF.jar     ← 客户端 jar（40,932,746 B）
.minecraft/assets/objects/**            ← 资源对象库（含自定义唱片）
.minecraft/assets/indexes/34.json       ← 资源索引（2.0 版本号）
hmcl-dev-3.6.12.279.exe                 ← 启动器
```

`level.dat`（gzip NBT）读出的关键字段：

```
Data.LevelName      = "ISCTF"
Data.DataVersion    = 5023          (MC 26.3 快照线)
Data.GameType       = 0             (生存)
Data.Difficulty     = 3 (hard), DifficultyLocked = 1
Data.allowCommands  = 0             ← 没有 OP，必须正常玩或逆向
Data.DataPacks.Enabled = [vanilla, file/data.zip]
```

进入游戏后玩家背包只有一本 `minecraft:written_book`（作者 `f00001111`），5 页中文：

> 欢迎来到ISCTF2026
> 这是一道简单题……你都可以轻松的解决这道题
> 解题的方法包括但不限于正常游玩、逆向分析等
> 解题的关键点在于你是否善于发现隐藏的东西
> 现在，根据指引，开始游戏吧

存档尺寸分布也给出了提示：overworld 有 4 个 region（`r.-1.-1` / `r.-1.0` / `r.0.-1` / `r.0.0`，合计 ~16.9 MB），而 `the_nether` / `the_end` **只有 data/ 没有 region/** —— 末地是运行时生成的，真正的数据只能在 jar 和 assets 里。

---

## 1. 纯 Python 解析 region 文件

没有用 `amulet`/`nbtlib`，手写了一个最小 NBT 读取器（`nbt.py`），因为后面要反复扫 region，装依赖反而慢。

关键点（踩过的坑）：

- region 文件每个 chunk 的 4 KB 头里，`(offset<<8) | sectorCount`，然后每 chunk 数据开头是 `[u32 length][u8 compressionType][payload]`。
- **`compressionType == 1` 是 gzip，`== 2` 是 zlib**。一开始写反了，遍历 1024 个槽位返回 0 个 chunk，排查了半小时。
- 26.x 的 chunk 内 NBT 仍有 `block_entities` 列表，命令方块是 `minecraft:command_block` 类型，命令文本在 `Command` 字段。

`dump_commands.py` 递归 walk 所有 region 的 NBT，抓任意层级下名为 `Command` 的字符串，去重后得到 **183 条唯一命令**。

---

## 2. Part 1 — 命令方块里的第一段

在 `r.-1.-1.mca` 的 chunk `[25, 31]` 里找到：

```mcfunction
execute as @a[x=-109,dx=38,y=62,dy=15,z=-19,dz=38] at @s \
  if block -8 61 -10 minecraft:gold_block \
  if block ~ ~-1 ~ minecraft:emerald_block \
  run tellraw @s [{text:"Part 1  ",color:"gray"},{text:"ISCTF{ConGratu1ati",color:"gold",bold:1b}]
```

配套的 `title`：

```mcfunction
... run title @s subtitle {text:"这是flag的第一部分，后面的部分需要你自己去寻找",color:"gray"}
... run title @s title {text:"Part 1",color:"gold",bold:1b}
```

触发条件是**站在绿宝石方块上**（`~ ~-1 ~` 是 `emerald_block`），且下方机关位 `-8 61 -10` 被设为金块。

> 正常玩法路线也还原出来了：这一格是 Boss 战的结算位。`-7 61 -10` 放不同方块决定 Boss 强度——
> redstone+air 是 300 HP 木剑，netherite_block 是 50 HP 但玩家拿附魔下界合金套 + 12 个金苹果。
> 打赢后 `setblock -6 61 -10 redstone_block`，触发传送链 `tp @s 40 64 0` → `0 64 0` → `-104 64 0` → `-75 64 0` → `80 64 0` → `88 49 16`。

**Part 1 = `ISCTF{ConGratu1ati`**（注意结尾停在 `ati`，是半截词）。

命令方块里剩下的 178 条全是剧情 `title`/`tellraw`（「放弃？」「迷茫」「秒杀」「你也尝试过克服困难，但依旧会失败吗」……）和给装备的 `item replace`，**没有任何 Part 2/3**。这一步排除掉「命令方块里还藏着后半段」的可能。

---

## 3. Part 3 — 末地诗的隐藏颜色码

因为 `the_end` 没有 region 目录，末地诗只能从 jar 里找。靶向扫描 `ISCTF.jar` 全部 34,229 个条目：

```
$ python jarscan.py
HIT assets/minecraft/texts/end.txt          ISCTF
HIT net/minecraft/.../SpeleothemUtils.class  part2   （原版代码，误报）
```

`end.txt` 是 MC 通关后滚动的终末之诗，出题人把它整个改写成了一篇中文长文（2730 B / 133 行）。开头：

> 恭喜你 你到达了终点
> 无论你是怎样到达的
> 无论你用什么方式看到这段文字
> 但是 终点并不是答案
> **就像这也只是flag的一部分**
> 真正重要的是过程 是努力 是付出 是收获

中间讲「乌托邦」，末尾一段开始出现 `§` 格式化代码：

```
§5在我大一的时候

§9我有幸遇到了我的引路人学长

§6我们谈论了一个下午

§f我记不清我们说了什么

§7但我仍然记得 在他的眼睛里

§5我看到了那个叫做希望的光
...
§d就已经足够了
```

全文**恰好 18 个 `§`**，按出现顺序把每个 `§` 后面的那个字符取出来：

```
5 9 6 f 7 5 7 2 5 f 4 f 7 7 6 e 7 d
```

拼成 `596f75725f4f776e7d`，是 hex：

```python
bytes.fromhex("596f75725f4f776e7d")  # b'Your_Own}'
```

**Part 3 = `Your_Own}`** —— 结尾自带 `}`，说明这就是最后一段。

> 设计很巧：`§` + hex 字符天然是合法的 MC 颜色码（`§5` 深紫、`§9` 蓝、`§6` 金、`§f` 白、`§7` 灰、`§2` 绿、`§4` 深红、`§e` 黄、`§d` 浅紫），
> 正常玩家看到的是「一段有颜色渐变的诗」，只有注意到 `§` 后面字符构成 hex 的人才能取出来。

---

## 4. Part 2 — 唱片里的摩斯

剩下的缺口就是 Part 2。存档里的牌子给足了提示（`r.0.-1.mca` chunk `[2,31]`）：

```
仔细聆听
音乐中藏着flag
```

以及 `[1,31]` / `[4,30]` 的命令方块：

```mcfunction
give @s minecraft:music_disc_13[minecraft:jukebox_playable="minecraft:dystopia"] 1
give @s minecraft:music_disc_cat[minecraft:jukebox_playable="minecraft:ham"] 1
```

### 4.1 从 asset index 里把 ogg 挖出来

jar 里**没有** `assets/minecraft/sounds`，音频全在 `.minecraft/assets/objects/` 这个 SHA1 寻址的对象库里。靠 `assets/indexes/34.json`（5149 个 object）反查：

| 逻辑路径 | SHA1 | 大小 |
|---|---|---|
| `minecraft/sounds/records/ham.ogg` | `2748a767c6976564c40351cf378c76b3e867741a` | 2,007,893 |
| `minecraft/sounds/records/dystopia.ogg` | `db0f317f5ed19a0b4ffdbcf64cd8cd7d35efa509` | 2,717,742 |

```
.minecraft/assets/objects/27/2748a767c6976564c40351cf378c76b3e867741a  → ham.ogg
.minecraft/assets/objects/db/db0f317f5ed19a0b4ffdbcf64cd8cd7d35efa509  → dystopia.ogg
```

| 文件 | 编码 | 时长 | 元数据 |
|---|---|---|---|
| `ham.ogg` | Vorbis 44100 Hz mono | 248.9 s | 无 ARTIST，`encoder=Lavc60.6.101 libvorbis` |
| `dystopia.ogg` | Vorbis 44100 Hz stereo | 190.5 s | `ARTIST=乌托邦P/f00001111` |

先是手工解析了 Ogg 页结构（`oggdump.py`）：ham 477 页、dystopia 631 页，都是干净的 Vorbis（标识头 30 B、注释页、末页 EOS），**没有多余页、没有尾随垃圾** —— 排除「文件附加数据」这条路。

### 4.2 先排除两个错误方向

**ham.ogg（「宇宙声音」）不是载体。** 频谱上它有一条 ~1722 Hz 的稳定窄带，看起来很像 FSK。实测：

- `fsk.py`：主峰集中在 1550 Hz（2301 帧）与 1905 Hz（2610 帧），跑长直方图 74 个 len=1、115 个 len=10、324 个 len=11 —— 是音乐节拍的调制产物，不是编码数据。
- 20.8 kHz 以上高频带能量极低（band rms 9.70 vs 全曲 23366），包络是连续音乐起伏，无数字台阶 → **没有超声载波**。
- 用 `sweep.py` 扫 300–3600 Hz / 步长 20 Hz，最高分命中全是 `T T E E T T E…` 这类无结构重复。

结论：ham 只是「宇宙声音」这个谜面本身，数据不在这里。

**现场录音也不含新信息。** 拿到的微信语音（4:11.18，AAC LC 48 kHz stereo）转成 mono 44.1 kHz 后测，主窄带 2217.9 Hz，ON/OFF 直方图分布与 ham 完全同构 —— 就是同一首曲子的外放录音。

### 4.3 dystopia.ogg 的 613.7 Hz 摩斯

对 `dy.wav` 做窄带包络：中心 **613.7 Hz**，带宽 12 Hz，`nfft=8192`，`hop=0.004` s，Otsu 阈值 **287**。

ON 段长度严格量子化成两个值：

- **127.7 ms** → 点 `.`
- **291.3 ms** → 划 `-`

间隔：31.9 ms（符号内）/ 187.6 ms（字符间）/ 更长为词间。比例接近标准的 1:3:1:3:7。

摩斯集中在全曲 **112.5 s – 150.5 s**（约 38 秒）。其余位置：27.5 s 与 104.4 s 各有一个 4 ms / 16 ms 的孤立伪影，150.5 s 之后是 47.9/59.9/91.8/75.8 ms 的不规则尾音（非编码）。首尾各有一个孤立的 `E` 和 `H`，是唱片起止杂音，丢弃。

解出 40 个字符：

```
KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH
```

### 4.4 Base32 解开

这串是合法的 Base32 字母表（A–Z + 2–7），长度 40 正好是 5 字节的整数倍，**无需 padding**：

```python
>>> import base64
>>> base64.b32decode("KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH")
b'Part 2: on5_On_C0mpleting'
```

反向验证：

```python
>>> base64.b32encode(b'Part 2: on5_On_C0mpleting').decode()[:40] == "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"
True
```

**Part 2 = `on5_On_C0mpleting`**（`Part 2: ` 是出题人的标注前缀，不属于 flag）。

---

## 5. 拼接

```python
p1 = "ISCTF{ConGratu1ati"      # 命令方块
p2 = "on5_On_C0mpleting"       # dystopia.ogg → 摩斯 → Base32
p3 = "Your_Own}"               # end.txt 颜色码 → hex
flag = p1 + p2 + "_" + p3
```

```
ISCTF{ConGratu1ation5_On_C0mpleting_Your_Own}
```

两处拼接点的判定依据：

1. `ati` + `on5` → `ation5`。`Congratulations` 的 leet 写法，Part1 明显是被故意截断在词中间，**不加分隔符**。
2. `ting` + `Your` 之间补 `_`。Part 3 自己也带下划线（`Your_Own`），说明全 flag 以下划线分词；`C0mpleting` 是完整单词，后面必须断开。

---

## 6. 复现脚本索引

全部在 `isctf/misc/minecraft/`，纯标准库，无第三方依赖：

| 脚本 | 作用 |
|---|---|
| `nbt.py` | 最小 NBT 解析器（gzip/zlib 自动识别，字符串 utf-8→gbk 回退） |
| `scan_region.py` | 遍历 region 1024 个槽位、解压、抽字符串 |
| `dump_commands.py` | 抓全部 `Command` 字段 → `commands.json`（183 条） |
| `hunt.py` | region/dat/json/jar 全量关键字扫描 |
| `jarscan.py` | 扫 jar 全量字节找 `ISCTF{`/`Part 2` |
| `enddecode.py` | 取 `end.txt` 的 `§` 码 → hex → ASCII |
| `oggdump.py` | 手工解析 Ogg 页（查隐藏页/尾随数据） |
| `assetscan.py` | 通过 `indexes/34.json` 反查 asset 对象 |
| `spec_analyze.py` / `fsk.py` / `band.py` / `bandenv.py` | ham.ogg 的 FSK / 超声载波排除 |
| `mdec3.py` | 最终摩斯解码器（`band_env` / `runs` / `decode`） |
| `sweep.py` | 300–3600 Hz 全频段扫摩斯候选 |
| `final.py` | 三段拼装 + 长度/roundtrip 校验 |

ffmpeg（解 ogg → wav）：

```
ffmpeg -i ham.ogg      -ac 1 -ar 44100 ham.wav
ffmpeg -i dystopia.ogg -ac 1 -ar 44100 dy.wav
```

---

## 7. 出题思路还原

这道题的三段正好对应三种「发现隐藏东西」的能力：

- **Part 1** 是**正常游玩**能拿到的 —— 打赢 Boss 站在绿宝石方块上，游戏自己会告诉你。
- **Part 2** 是**信号层**的 —— 唱片听起来是正常音乐（`dystopia` 确实是一首完整的曲子，`乌托邦P` 合作），
  但 613.7 Hz 上叠了一段摩斯。需要想到去看频谱 / 做窄带包络，且解得出的 Base32 还得认出来。
- **Part 3** 是**文本层**的 —— 末地诗正常读是一篇很长的鸡汤，`§` 颜色码看起来只是排版。
  只有注意到「18 个 `§` 后面跟的字符刚好全是 hex」才能取出来。

出题人在 `end.txt` 里写了「就像这也只是flag的一部分」，算是给逆向党的自我指涉提示。
