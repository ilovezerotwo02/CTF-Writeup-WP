# ISCTF 2026 — Other「windowswap」Writeup

## Flag（待提交确认）

拍摄点已用 4 个地标的方位角交会定位（见第 3 节），候选按可能性排序：

1. `ISCTF{AMSTERDAM_MINERVAHAVEN_DANZIGERKADE}`（拍摄楼所在的港池 + 街道）
2. `ISCTF{AMSTERDAM_NIEUWE_HOUTHAVEN_DANZIGERKADE}`（窗外前景的港池 + 街道）
3. `ISCTF{AMSTERDAM_HOUTHAVEN_DANZIGERKADE}`

已判错：`AMSTERDAM_HOUTHAVEN_PONTSTEIGER`、`AMSTERDAM_HOUTHAVEN_HAPARANDADAM`、`AMSTERDAM_HOUTHAVEN_LIBAU_EILAND`、`AMSTERDAM_NIEUWE_HOUTHAVEN_PONTSTEIGER`、`AMSTERDAM_PORT_OF_AMSTERDAM_PONTSTEIGER`。这几个都错在把拍摄点当成了 Pontsteiger，并且假设镜头朝正北。

## 1. 画面元素（放大后）

| 位置 | 元素 | 识别 |
|---|---|---|
| 对岸左 | 灰色海军舰艇（舷号 A834 等）、大型码头吊、亮绿色工作船 | **Damen Shiprepair Amsterdam** 的南侧码头 |
| 对岸中 | 大片游艇码头，后面是长条玻璃楼和高层住宅 | **Amsterdam Marina** + Kraanspoor / NDSM 住宅 |
| 对岸右 | 白色船体，顶上 5 个红色方块 | NDSM 的 **Botel**，红块是屋顶巨型字母 B-O-T-E-L |
| 最右边缘 | 深色高塔吊 | **Faralda NDSM Crane Hotel** |
| 前景 | 长堤（树、系船柱、蓝色航道牌），堤内两排顶盖推驳 | **Nieuwe Houthaven** 港池及其外侧的 **Strekdam** |

## 2. 关键坐标（OpenStreetMap）

| 地标 | 坐标 |
|---|---|
| Damen 南侧码头吊（海军舰艇停靠处） | 52.4059, 4.8841 |
| Amsterdam Marina（中部） | 52.4040, 4.8858 |
| Botel（NDSM-pier 3） | 52.40089, 4.88972 |
| Faralda Crane Hotel | 52.3994, 4.89484 |
| Nieuwe Houthaven 港池 | 52.397–52.404, 4.875–4.882 |
| Strekdam | 52.399–52.4035, 4.877–4.883 |
| Moxy / Residence Inn Amsterdam Houthavens（Danzigerkade 175/177） | 52.4014, 4.8748 |

## 3. 方位角交会定位

照片宽 1659 px，按 iPhone 主摄约 69° 水平视角，把像素位置换算成相对画面中心的角度：

| 地标 | 照片 x | 相对角 |
|---|---|---|
| 海军舰艇 | ≈540 | −12.0° |
| Marina | ≈950 | +5.0° |
| Botel | ≈1530 | +29.1° |
| Faralda 塔吊 | ≈1645 | +33.9° |

在 52.385–52.415 × 4.85–4.90 的网格上逐点计算「地标真实方位角 − 相对角」，取四个值方差最小的点：

```
最优解：52.4018, 4.8746   残差 0.27   镜头朝向约 67°（东北偏东）
```

用 Danzigerkade 175/177 酒店楼验算：

| 地标 | 真实方位 | 相对角 | 推出的镜头朝向 |
|---|---|---|---|
| 海军舰艇 | 51.6° | −12.0° | 63.6° |
| Marina | 68.8° | +5.0° | 63.8° |
| Botel | 93.2° | +29.1° | 64.1° |
| Faralda | 99.3° | +33.9° | 65.4° |

四个地标推出的朝向只差 2° 以内，拍摄点就是 **Minervahaven 港池尖端、Danzigerkade 上的 Moxy / Residence Inn Amsterdam Houthavens 酒店楼**。窗外正下方是 Nieuwe Houthaven 的推驳系泊桩（港务局公布的 *Nieuwe Houthaven duwbakpalen*），再往外是 Strekdam 和 IJ 河。

### 为什么之前错判成 Pontsteiger

第一次假设镜头朝正北，又把海军舰艇的位置取成 Damen 的地址点（内陆 Vasumweg），算出来恰好也能在 Pontsteiger 附近凑上。改用码头吊的实际位置，并加入 Botel 和 Faralda 两个独立地标后，解唯一地落在 Minervahaven。

## 4. 结论

- 城市：Amsterdam
- 港口：Minervahaven（拍摄楼所在港池）；窗外港池是 Nieuwe Houthaven
- 街道：Danzigerkade

## 参考

- OpenStreetMap（Overpass / API 0.6 map 调用 + Nominatim）
- [Port of Amsterdam: Nieuwe Houthaven duwbakpalen](https://www.portofamsterdam.com/sites/default/files/2020-06/nieuwe_houthaven_duwbakpalen_1.0.pdf)
- [Damen Shiprepair Amsterdam](https://www.damen.com/companies/shiprepair/damen-shiprepair-amsterdam)
