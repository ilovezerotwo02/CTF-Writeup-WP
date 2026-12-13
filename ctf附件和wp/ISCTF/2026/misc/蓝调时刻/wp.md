# 蓝调时刻 — WP（隐藏层已全部还原，flag 待确认）

**状态：卡在最后一步。** 已还原海报背面、频谱图诱饵、WAV 尾部加密 ZIP 与 base64 隐写提示；
`candidates.txt` 的 ZipCrypto 密码（即"底噪里那晚的最后一句话"）尚未解出，因此真 flag 未确认。

**已知假 flag：`ISCTF{THIS_IS_FAKE_FLAG}`**（用频谱图写在 12–20 s / 1000–2000 Hz，纯诱饵）

**附件**：`poster.png`（1600×1044 RGB）、`readme.txt`、`旋律.wav`（44.1 kHz / 16 bit / stereo / 36.0 s）

---

## 题面拆解

> 1974 年 11 月 2 日，地下电台"蓝调时刻"在播完最后一首歌之后停播。
> 四十多年后，档案室只找回一张海报和一段录音。
> 海报背面似乎有人用铅笔写过什么；录音的底噪里，也许还留着那晚的最后一句话。

四条线索对应四层：

| 线索 | 实际落点 |
|---|---|
| 海报背面铅笔字 | PNG 的 IDAT 里多出来的 56 行扫描线 |
| 98.7 MHz | 海报正面调谐刻度（也怀疑过是载波频率，验证无果） |
| 录音深处 / 底噪里最后一句话 | 应为 ZipCrypto 密码，见第 4 节 |
| "旋律" | 频谱图假 flag + WAV 尾部挂 ZIP + base64 隐写 |

---

## 1. 海报背面：IDAT 里多出的 56 行扫描线

`poster.png` 的 chunk 很干净（IHDR → tEXt → 38 个 IDAT → IEND），IEND 后无追加数据；
`tEXt` 只是 `CTF-AI-Notice: Human-solve challenge; AI-assistance policy applies.`（干扰项）。

关键在 **IDAT 解压后的长度**：

```
IHDR 1600×1044, RGB → 每行 1600*3+1 = 4801 B，共 5,012,244 B
zlib 解压 IDAT 得到 5,281,100 B
多出 268,856 B = 56 × 4801   ← 正好 56 行扫描线
```

也就是说作者把一张 **1600×56** 的"唱片标签"图接在 1044 行像素数据后面一起压缩了，
标准解码器按 IHDR 只读前 1044 行，完全看不见。把多余 56 行按 PNG filter（bpp=3）逐行还原即可：

```python
raw = zlib.decompress(idat)          # idat = 所有 IDAT chunk 拼接
extra = raw[4801*1044:]
for r in [extra[i*4801:(i+1)*4801] for i in range(56)]:
    f = r[0]                          # 0/1/2/3/4 五种 filter
    ...                               # 逐字节用 a=左、b=上、c=左上还原
Image.fromarray(img).save('poster_back.png')
```

还原出来是一张极暗的条带（像素值 6–39），拉伸对比度后可读：

```
———————   B L U E   B I T  /  T A K E S   T W O   ———————
                      S I D E   B  /  1 9 7 4
```

> 直接看原图/位平面/高通残差都看不到；必须比对 `len(zlib.decompress(IDAT))` 与
> `(w*3+1)*h`。这是本题最隐蔽的一层。

`BLUE BIT / TAKES TWO` 与 `SIDE B / 1974` 是唱片 A/B 面式的线索，
推测指向 **"两个 bit / 两个声道 / 两处合起来"**，以及后面的 base64 隐写（1 个 `=` 藏 2 bit）。

---

## 2. 录音：频谱图里的假 flag

`旋律.wav` 左右声道高度相关（corr ≈ 0.992），12–20 s、1000–2000 Hz 用能量画字，
L、R、L+R、L−R、倒放都能看到同一行：

```
ISCTF{THIS_IS_FAKE_FLAG}
```

明显是诱饵。其余频段（含 14–22 kHz、0–1 kHz、极窄 ±1.5 dB 对比度、频率背景归一化残差、
反相"挖空"残差）都只有均匀噪声，没有第二行字。

音频本体是一段 36 s 的合成旋律（C3/C4 等谐波 + 49 Hz 低音 + 底噪），31.5 s 后音乐停止、
只剩稳态噪声与 49 Hz 持续音（包络恒定，无摩斯开关、无 BPSK 相位跳变、无倒谱回声峰值）。

---

## 3. WAV 尾部挂着一个加密 ZIP

WAV 的 RIFF size 字段故意写小，尾部追加了数据：

```
offset 6,350,444 : LIST/INFO  INAM = "base64隐写"（GBK 字节 d2fe d0b4）
offset 6,350,476 : PK\x03\x04 ... 1,478 B ZIP（在 RIFF 声明长度之外）
```

ZIP 结构：

| 字段 | 值 |
|---|---|
| 成员 | `candidates.txt` |
| flag | `0x0801` → ZipCrypto 加密 |
| method | 8 (deflate)，csize 1340 / usize 4980 |
| CRC | `0x5943EAC0` |
| 文件注释 | `base64隐写`（UTF-8，写在 central directory 的 comment 里） |

**提示出现两次**（WAV 元数据 + ZIP 注释），明确指向 base64 隐写：
`candidates.txt` 应是几十行 base64 字符串，用尾部 `=` 的冗余位藏了最终内容。

> ZipCrypto 校验字节为 `CRC>>24 = 0x59`；用 7-Zip 造了个已知密码样本校准过校验函数，
> 所以后面的爆破结果可信。

---

## 4. 卡点：ZIP 密码 = "底噪里那晚的最后一句话"

密码应为一句短语（很可能是英文的电台告别语），需要从录音里"听"出来。
本机没有 ASR（`faster-whisper` 因网络中断装不上，Windows 离线识别的 .NET 调用被安全策略挡了），
所以改用了穷举 + 信号分析，结论如下：

**已排除的隐写路径**

- 音频 LSB：按采样 / 按字节 / 低 2 bit / 双声道 XOR·AND·交错 / 倒序 / 各种步长 —— 无文本、无 base64 串、无文件头
- 频谱图：全频段、高低频、极窄动态范围、L±R、倒放、频率背景归一化 —— 除假 flag 外无图案
- 摩斯 / OOK：全频段双峰扫描、49 Hz 与 987 Hz 载波包络、末尾 31.5–36 s 窄带开关 —— 均无点划节奏
- 回声隐藏（倒谱 5–200 samples）、相位调制（49 Hz 复解调相位 std 0.19 rad）—— 无编码
- SSTV：1100–2400 Hz 能量重心无锯齿扫描（std 仅 120 Hz，自相关无 ~150 ms 周期）
- 疑似摩斯的"3–4 帧 / 11–13 帧"规律游程：出现在 1723/1680/1335/1938 Hz 等 bin，
  但只集中在 12–20 s，正是**假 flag 字形的点阵扫描线**（竖笔画 3–4 帧、横笔画 13 帧），不是点划
- 两声道延迟：互相关峰值恒为 lag=0，梳状陷波不是延迟编码
- 海报 LSB / 隐藏行 LSB / 2-bit 位平面 / 位平面 XOR / 灰度分段 —— 无第二层数据
- ZIP 伪加密：清 flag 后直接 inflate 失败，是真加密

**已爆破的密码空间**（先用 ZipCrypto 单字节校验快筛，再用 `zipfile.read()` 完整解密+CRC 复核）

- 13,743 个主题候选（BLUE/HOUR/BIT/TAKES/TWO/SIDE/1974/98.7/987/LAST/TRANSMISSION/ISCTF/FAKE/BASE64/CANDIDATES/Mineroid 等，含大小写与分隔符变体）
- 6,780 个扩展候选（作者名、文件名、经典电台告别语如 "Good night and good luck"、"signing off"、"over and out"、中文、常见弱口令）
- 1,101 个变换候选（反写、hex、base64 编码后的字符串、两行文字的各种拼接）
- 346 个整句短语变体
- 1,727,604 个 1–4 位 `[a-z0-9]` 短密码

全部未命中。快筛的命中数均符合 1/256 假阳性率，逐条完整验证无真密码。

> 结论：密码不是短串、不是常见主题词的简单拼接，**大概率是一句需要人耳听辨的语音**
> （题面"最后一句话" + PNG 里 `Human-solve challenge` 的 tEXt 也在暗示这一点）。

---

## 5. 拿到密码后的收尾（一步到位）

```bash
7z x -p'<最后一句话>' trailing.zip       # 或 python zipfile: zf.read(name, pwd=...)
```

然后按 WAV/ZIP 两处提示做 base64 隐写解码（`solve.py` 里已实现）：

```python
TBL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
bits = ""
for line in open('candidates.txt'):
    line = line.strip()
    if   line.endswith("=="): bits += format(TBL.index(line[-3]) & 15, "04b")   # 4 bit
    elif line.endswith("="):  bits += format(TBL.index(line[-2]) & 3,  "02b")   # 2 bit
secret = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)-7, 8))
```

`TAKES TWO` 在这里也能对上：每个 `=` 恰好带 2 个可隐写位。

---

## 踩坑记录

- **PNG 隐写不一定在 LSB**：本题藏在 IDAT 解压后的"多余扫描线"里，必须校验解压长度。
- 多余行的 filter 类型混用（1/2/3），必须按 PNG 规范逐行解，且首行 `prev` 取全 0。
- WAV 的 `LIST` chunk 与尾部 ZIP 都在 RIFF 声明长度之外，`wave` 模块读不到，要按字节找 `PK\x03\x04`。
- 频谱图里的 `ISCTF{...}` 是假 flag，别急着提交。
- ZipCrypto 快筛只有 1 字节校验，1/256 假阳性，**必须**用完整解密 + CRC 复核。

## 复现文件

| 文件 | 说明 |
|---|---|
| `solve.py` | 一键复现第 1、2 层，并内置第 5 层的 base64 隐写解码函数 |
| `_extracted/poster_back.png` | 还原出的海报背面 1600×56 条带 |
| `_extracted/trailing.zip` | 从 WAV 尾部切出的加密 ZIP |
| `../_work/w_蓝调时刻/` | 分析过程产物（频谱图、位平面、爆破脚本、放大/降噪音频等） |

## 下一步

1. 人工听 `旋律.wav`（重点 31.5–36 s 底噪段，以及 L−R 放大版 `../_work/w_蓝调时刻/diff_amp16.wav`），
   把听出的那句话按原样（大小写/空格）当 ZIP 密码试。
2. 若平台有 hint 或公开 WP，直接取密码。
3. 拿到密码后跑 `solve.py` 的 `step3_after_password()`，解出的 secret 即为最终 flag。
