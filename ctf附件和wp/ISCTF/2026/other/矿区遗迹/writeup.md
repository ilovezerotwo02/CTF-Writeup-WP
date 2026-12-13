# ISCTF 2026 — Other（OSINT 3）「矿区遗迹」Writeup

## Flag

```
ISCTF{MOITINHA_CRUSHING_PLANT}
```

✅ 已提交通过。

> 踩坑：要的是**英文名** Moitinha Crushing Plant（Moitinha 破碎厂）。葡萄牙语原名 `MOINHOS_BRITADORES_DA_MOITINHA` 会被判错。题目附件（`04.csv`）全是英文，这也提示答案用英文名。

## 1. 用植物定区域

`03.txt`：石南属 *Erica*，种加词残存 `...ensis`，生长在酸性矿水和金属矿渣上，与伊比利亚黄铁矿带相关，葡萄牙有局部记录。

→ ***Erica andevalensis***：伊比利亚黄铁矿带（Andévalo）特有的耐金属植物，在葡萄牙境内的分布就在 **São Domingos 矿（Mina de São Domingos，梅尔托拉）**。

## 2. 两张照片分别是什么

把附件照片和 IGME 档案 *Conjunto mineiro 4 – Mina de São Domingos* 里的配图逐张比对：

| 附件 | 对应 IGME 条目 | 依据 |
|---|---|---|
| 01.jpg | **DISTRIBUIDOR DO MINÉRIO / Descarregador de Minério**（矿石分配/卸矿站，位于露天坑西侧的 "cais do minério"） | 同一面长墙、底部一排约 10 个卸料口、顶上一排混凝土立柱，完全一致 |
| 02.jpg | **MOITINHA**（Moinhos Britadores da Moitinha） | 带高圆烟囱的焙烧炉 + 无顶石砌破碎厂房，与档案配图是同一组建筑的另一侧 |

两张图来自同一矿区的两个设施，所以要靠 `04.csv` 决定是哪一个。

## 3. 用运输记录定设施

`04.csv`：

| 记录 | 阶段 | 铁路位置 | 物料 | 方式 |
|---|---|---|---|---|
| R-01 | 进 | 上层支线 | 原矿 | 铁路运抵受料层 |
| R-02 | 出 | 下层支线 | 已处理矿 | 靠重力卸入车皮 |

**Moitinha 条目（IGME）**：

> A unidade de trituração era servida, **a montante, por um ramal do caminho-de-ferro** … **numa cota superior** à dos moinhos. **A jusante, o mineral triturado era descarregado, igualmente por gravidade, nos vagões em circulação noutro ramal** de caminho-de-ferro …

**Moitinha 页面（DGEG Roteiro das Minas，英文）**：

> The grinding unit was served by an extension of the railway … at a higher level than the mills. The ground mineral was unloaded by using gravity, into the circulating wagons on a section of railway …

「上层支线运入原矿 / 下层支线重力卸出已处理矿」与 Moitinha 逐项对应。

**分配站条目（IGME）**：矿车由钢缆沿斜坡拉上结构顶部卸料，矿石按隔仓（toldas）分开后装入运输车皮，再运往 **Centro de Britagem da Moitinha** 或 Achada do Gamo 硫磺厂、Pomarão 港。它只做分仓转运，不是「处理」设施，也没有两条支线的描述。

结论：设施是 **Moitinha 破碎厂**。

## 4. 名称的几种写法

最终答案是英文 **Moitinha Crushing Plant**。资料里的几种写法：

| 来源 | 写法 |
|---|---|
| 平台接受的答案 | **Moitinha Crushing Plant** ✅ |
| IGME 遗产要素清单 / 照片标题 | Moinhos Britadores da Moitinha（判错） |
| IGME Moitinha 条目正文 | central de Britagem da Moitinha |
| IGME 分配站条目 | Centro de Britagem da Moitinha |
| DGEG Roteiro das Minas（英文） | Moitinha … mining grinding mills |
| DGEG 图片说明 | edifício da britagem |

没有找到 SIPA（葡萄牙建筑遗产库）里的正式登记名。

## 参考

- IGME，*4_Conjunto minero_Mina S. Domingos.pdf*（第 13 页分配站、第 23–24 页 Moitinha）：<https://info.igme.es/geofpi/docs/mapas/PATRIMONIO_400K_ZSP_2020/PATRIMONIO_CONJUNTOS_MINEROS/4_Conjunto%20minero_Mina%20S.%20Domingos.pdf>
- [DGEG Roteiro das Minas — Moitinha](https://roteirodasminas.dgeg.gov.pt/en/lista-de-pontos/moitinha-en-1/)
- [Fábrica do Enxofre de Achada do Gamo — ProGEO](https://geossitios.progeo.pt/geosites/fabrica-do-enxofe-de-achada-do-gamo-mina-de-s-domingos)
