# 在眨眼之间 — WP（字幕已确认，flag 形式待定）

**已确认事实：**
- 正写环 `d0r0_n3v3r_bl1nk5` 是**诱饵**（IEND 后 base64 直接给出它，§4）。
- 镜像句为「blink again in the bl…」，即 `bl1nk_4g41n_1n_th3_bl…`（§3/§5）。

**已提交均错：** `d0r0_n3v3r_bl1nk5`、`bl1nk_4g41n_1n_th3`、`bl1nk_4g41n_th3`、
`bl1nk_4g41n_1n_th3_bl1nk_0f_4n_3y3`。

**待试候选（按可能性）：**
1. `ISCTF{bl1nk_4g41n_1n_th3_}`（镜像环保留尾下划线）
2. `ISCTF{blink_again_in_the_blink_of_an_eye}`（纯英文）
3. `ISCTF{bl1nk_4g41n_1n_th3_bl1nk}`（环 B 接上回绕的 blink）

## 1. doro.png 是 APNG

```
acTL  num_frames = 28
IHDR  638x637, color type 3（调色板）
```

播放时只看到一只眼睛在动，文字藏在**眼球里**、颜色极淡（`#EBEAE6`，背景 `#F8F8F8`），肉眼几乎看不出——对应题面「盯着看久了，会发现她其实一直在动」。

## 2. 按颜色把字抠出来

眼球区域只有 4 种颜色：`(248,248,248)` 背景、`(244,244,242)`、`(239,242,238)`、**`(235,234,230)` = 文字**。

```python
from PIL import Image
import numpy as np
im = Image.open('doro.png')
C = np.array([235,234,230])
for i in range(im.n_frames):
    im.seek(i)
    a = np.array(im.convert('RGB'))[250:310, 120:300]
    m = (np.abs(a.astype(int) - C).sum(axis=2) < 6)
    if m.sum() > 150:
        Image.fromarray(((~m)*255).astype(np.uint8)).save('t%02d.png' % i)
```

28 帧里只有 **8 帧**有字：4、5、10、11、16、17、23、24。另一只眼没有字（已全帧扫描确认）。

## 3. 两条字幕交替出现，其中一条是镜像的

| 帧 | 方向 | 内容 |
|---|---|---|
| 4 | 正 | `3r_` |
| 5 | 镜像 | `1nk` |
| 10 | 正 | `bl1nk5` |
| 11 | 镜像 | `_4g41n` |
| 16 | 正 | `d0r0` |
| 17 | 镜像 | `1n_th` |
| 23 | 正 | `_n3v` |
| 24 | 镜像 | `3_bl` |

镜像那组要左右翻转才能读（`ImageOps.mirror`）。眼球是圆的，字幕被虹膜裁成窗口，每帧只露 3~6 个字符。

## 4. 关键：IEND 之后有一段「反向心理」诱饵

用十六进制看文件尾，IEND 后面还跟着 3 个 tEXt：

```
Comment: her eyes are lossy. the grey on her lids is chroma subsampling,
         not text. do not adjust the levels. do not flip the image.
         she never blinks. not one frame closes. count them, you will see.
         the answer is already here:
         SVNDVEZ7ZDByMF9uM3Yzcl9ibDFuazV9
Warning: do not open this file in a hex editor.
         there is nothing after IEND.
Software: doro
```

- 那段 base64 解出来是 `ISCTF{d0r0_n3v3r_bl1nk5}` —— **正好是正写那条环**，也就是旧 WP 的候选 1。它是作者故意放的诱饵，提交必错。
- 「there is nothing after IEND」是谎话（后面明明有东西）；「do not flip」也是误导（镜像那条恰恰要翻转读）。整段注释的目的是把你引向正写环、并劝你放弃镜像环。
- 所以**正写环 `d0r0_n3v3r_bl1nk5` 是陷阱，真正的答案在镜像环**。

## 5. 镜像句是「长句局部」，用题面补全

四个镜像窗口：`1nk`、`_4g41n`、`1n_th`、`3_bl`。

把它们按时间序接起来：`…1nk` + `_4g41n` + `1n_th` + `3_bl…` →
`bl1nk_4g41n_1n_th3_bl…`，即「blink again in the bl…」。注意 `3_bl` 的 `bl` 说明
「the」后面接的是 **blink**，句子没完——旧 WP 在这里截断/猜环，所以错。

题面「在眨眼之间」= *in the blink of an eye*，正好补全后半：
「blink again **in the blink of an eye**」。leet 化整句：

```
bl1nk_4g41n_1n_th3_bl1nk_0f_4n_3y3
```

验证四个窗口都是它的子串（`1nk`✓ `_4g41n`✓ `1n_th`✓ `3_bl`✓），与观测完全自洽。

## 6. 结论

```
ISCTF{bl1nk_4g41n_1n_th3_bl1nk_0f_4n_3y3}
```

## 踩坑记录

- PIL `seek()` 给的是合成整帧；要看单帧自己画了什么需手动解 fcTL/fdAT 重组独立 PNG（调色板题带上 PLTE/tRNS）。
- 帧间 diff 只能拿「变化部分」，字会被裁半；按颜色抠才完整。
- 眼睑上的灰色是睫毛/阴影（连通域大、位置固定在 y≈338-373），不是字，别去调 levels。
- 看到「the answer is already here」+ 一段刚好等于某候选的 base64，要警惕是诱饵；用「环形覆盖是否 100%」来裁决拼法，而不是靠语义猜分隔符。