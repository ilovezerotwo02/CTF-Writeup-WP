---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: legacyOLED
方向: Misc
来源: https://raw.githubusercontent.com/jiegec/ctf-writeups/master/docs/2025-10-18-qiangwangbei-quals-2025/legacyoled.md, https://blog.wm-team.cn/index.php/archives/87/
抓取时间: 2026-12-13
完整度: 完整
---

# legacyOLED / Misc

## 题面
> 这么古老的玩意，怎么还有这么多人用？

附件 `LegacyOLED.sr` 是逻辑分析仪的采样文件。

## 分析

### 1. 认出协议
用 Sigrok 的 GUI **PulseView** 打开 `.sr`，看到两条线，用内置 **I2C decoder** 解析，得到一串 I2C command。

对照 datasheet 可知是 **SSD1306**（128×64 OLED，I2C 接口）。SSD1306 的显存按 page（8 行）+ column 索引，每次写 1 字节 = 8 个像素的竖列。

### 2. 思路
1. 从 PulseView 导出 I2C decode 结果（annotations）；
2. 写解释器模拟 SSD1306：解析写数据帧，按当前 page/column 指针把 bit 铺进 64×128 的位图；
3. 处理地址自增模式（page / horizontal / vertical）、`0x21` set column address、`0x22` set page address、`0xB0-0xB7` set page start；
4. 每处理完一帧就存一张 PNG，最后翻一遍所有帧。

### 3. 脚本（jiegec / Redbud）
关键逻辑：`control == 0x40` 是数据帧，其后每个字节按 LSB-first 铺 8 个像素；其它是命令帧。

```python
import numpy as np
from PIL import Image

arr = np.zeros((64, 128, 3), dtype=np.uint8)
data = bytearray()
page = 0; page_lo = 0; page_hi = 7
column = 0; column_lo = 0; column_hi = 127
mode = "page"; j = 0; s = ""
for line in open("annotations"):
    if "Data write" in line:
        s += line.split()[-1]
    if "Stop" in line:
        b = bytes.fromhex(s)
        if b[0] == 0x40:                       # 数据
            for byte in b[1:]:
                for i in range(8):
                    arr[page * 8 + i, column] = ((byte >> i) & 1) * 255
                if mode == "page":
                    column += 1
                    if column >= column_hi + 1: column = column_lo
                elif mode == "vertical":
                    page += 1
                    if page >= page_hi + 1:
                        page = page_lo; column += 1
                        if column >= column_hi + 1:
                            column = column_lo; page = page_lo
                elif mode == "horizontal":
                    column += 1
                    if column >= column_hi + 1:
                        column = column_lo; page += 1
                        if page >= page_hi + 1:
                            page = page_lo; column = column_lo
        else:                                    # 命令
            if b[1:] == b"\xaf": print("Display ON")
            elif b[1] >= 0xB0 and b[1] <= 0xB7:
                page = b[1] - 0xB0
            elif b[1:] == b"\x20\x01": mode = "vertical"
            elif b[1:] == b"\x20\x00": mode = "horizontal"
            elif b[1] == 0x21:
                column_lo, column_hi = b[2], b[3]; column = column_lo
            elif b[1] == 0x22:
                page_lo, page_hi = b[2] & 0x7, b[3] & 0x7; page = page_lo
        s = ""
        j += 1
        Image.fromarray(arr).save(f"result-{j}.png")
```

### 4. 找 flag
最后一帧是强网杯 logo（`legacyoled-logo.png`），没有 flag。往回翻，第 1095 帧是可疑图像；用 zsteg 抽 LSB：

```bash
$ zsteg -E b1,r,lsb,xy result-1095.png
Congratulations on your incredible success!  ... flag is qwb{Re41_Ma5te7-O5-S5Dl3o6_12C}!  You bre really smart...
```

## 脚本
`extract_logo.py`（W&M 版，直接从 `.sr` 的 zip 里读 `logic-1-1` 通道解 I2C）、`ssd1306_sim.py`（jiegec 版，读 PulseView 导出的 annotations）。

## flag
```
qwb{Re41_Ma5te7-O5-S5Dl3o6_12C}
```

## 备注
- 注意本题 flag 前缀是 `qwb{}` 而不是 `flag{}`，与官方 README 中其它题不同。
- 1042/1095 帧等编号按各自帧序不同可能略有出入，以实际跑出来的结果为准。
- W&M 的 WP 里本题只有一句「就是 I2C，懒得分析了，直接文件丢给 gpt，让他分析，让他写脚本」，脚本在其文章后段。
