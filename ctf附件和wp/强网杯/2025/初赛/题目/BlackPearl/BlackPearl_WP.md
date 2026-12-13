---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: BlackPearl
方向: Misc
来源: https://metaviii.github.io/2025/10/强网杯2025misc题解
抓取时间: 2026-12-13
完整度: 摘要
---

# BlackPearl / Misc

## 题面
> Captain Jack Sparrow is sailing the Black Pearl to have a rendezvous beyond his beloved horizon. However, he receives a strange signal. Could it be a new curse for the Black Pearl?

无线电/SDR 题：杰克船长收到一段奇怪信号。

## 分析（metaviii）

### 1. 原始 IQ 采样
附件 `1200000_fc.raw` 是**原始 PCM/IQ 采样**，采样率 1,200,000。用 gnuradio 建一个最小流图：`File Source(raw) → Throttle → QT GUI Frequency Sink/Waterfall`，把 variable 的 value 改成 `1200000` 就能看到频谱。

### 2. 频谱里藏着摩斯
在频谱图上往下拉、放大，能看到一串**摩斯码**点划关系。手工对照解出一长串，例如：

```
-.- .--- --.- -..- ...
```

丢进 dcode（或任意摩斯解码器）得到中间串。

### 3. 层层剥
摩斯解出来之后是 **base32**，base32 解码后得到一个 **rar** 压缩包（带密码）。

### 4. 密码在频谱图右上角
回到频谱图最右上方，能看到一行模糊的数字，形如：

```
1d3 c8 cy582dd
```

按掩码 `1d3c8c??82d?` 做掩码爆破，得到密码 `1d3c8c7582dd`。

### 5. 解包得 flag
```
flag{fa61cde1c174b-79a8-5cb9-3ea464e3dbca}
```

注：原文记录的 flag 内含连字符，按原样抄录。

## 备注
- 附件在百度网盘（提取码 `GAME`），本机未下载，无法复现中间串。
- 摩斯 → base32 → rar 掩码爆破这条链只有 metaviii 一份公开记录，未给出完整中间数据。
