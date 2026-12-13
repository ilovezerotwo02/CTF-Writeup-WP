# ISCTF 2026 — Other（OSINT 2）「旧厂铭文」Writeup

## Flag

```
ISCTF{STANDARD_GOLD_MILL_CA_299}
```

✅ 已提交通过。

> 踩坑：格式 `ISCTF{MILL_NAME_HAER_CODE}` 里的 `HAER_CODE` 是**编号本身**（`CA-299` → `CA_299`），不要再加 `HAER_` 前缀。`ISCTF{STANDARD_GOLD_MILL_HAER_CA_299}` 会被判错。

## 线索

| 铭文 | 补全 |
|---|---|
| A：`P... S... & CO. BUILDERS`，`..79` | **Prescott, Scott & Co.**，1879 |
| B：`H. J. B... & CO. BUILDERS`，`S.F.`，`..74` | **H. J. Booth & Co.**，San Francisco，1874 |

两家其实是同一家旧金山 **Union Iron Works** 的前后两个商号：1869 年由 H. J. Booth、George W. Prescott、Irving M. Scott 合伙经营，名为 H. J. Booth & Co.，后改为 Prescott, Scott & Co.。它们给美国西部矿山造过大量锅炉、蒸汽机和捣矿设备。

照片本身是典型的 HAER（Historic American Engineering Record）黑白大画幅照片：砖砌回火管锅炉、大飞轮、通往捣矿平台的楼梯。

## 调查

在 HAER 照片说明里同时搜 `Prescott Scott` 和 `Booth`，命中美国国会图书馆的一条记录：

> 57\. INTERIOR VIEW LOOKING NORTHEAST IN THE BOILER ROOM. NOTE THE FLY WHEEL FROM THE ORIGINAL STEAM ENGINE AND A STAIRWAY LEADING ONTO THE STAMP BATTERY FLOOR. MAKERS PLATE AT BASE OF STACK SAYS; PRESCOTT SCOTT AND CO. BUILDERS 1879. CAST INTO BOILER FRONT AT LOWER PLANT CORNER IT SAYS: H.J. BOOTH AND CO. BUILDERS, SF. 1874. — **Standard Gold Mill**, East of Bodie Creek, Northeast of Bodie, Bodie, Mono County, CA

说明里的飞轮、楼梯、两块铭牌（含年份和 S.F.）和附件完全对应。该设施的 HAER 编号为 **HAER CA-299**（这张是第 57 号照片，摄影 Jet Lowe，2000 年）。

- 设施：Standard Gold Mill（加州 Bodie 鬼镇的标准金矿捣矿厂）
- 编号：HAER CA-299 → 连字符换下划线 → `CA_299`

### 核实：HAER 照片索引原件

`https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca3000/ca3098/data/ca3098cap.pdf` 首页：

```
HISTORIC AMERICAN ENGINEERING RECORD
INDEX TO PHOTOGRAPHS
STANDARD GOLD MILL
(Bodie Gold Mill)
East of Bodie Creek, Northeast of Bodie
Bodie, Mono County, California
Photographer, Jet Lowe, October 2000
HAER No. CA-299
```

第 57 张照片说明：

```
CA-299-57 INTERIOR VIEW LOOKING NORTHEAST IN THE BOILER ROOM.
NOTE THE FLY WHEEL FROM THE ORIGINAL STEAM ENGINE AND A STAIRWAY LEADING ONTO THE STAMP BATTERY FLOOR.
MAKERS PLATE AT BASE OF STACK SAYS: "PRESCOTT, SCOTT AND CO. BUILDERS 1879",
CAST INTO BOILER FRONT AT LOWER PLANT CORNER IT SAYS: "H.J. BOOTH AND CO., BUILDERS, SF. 1874.
```

## 参考

- [LoC: Standard Gold Mill, Bodie — photo 57](https://loc.gov/pictures/item/ca3098.photos.194357p/)
- [LoC: Standard Gold Mill record](https://www.loc.gov/item/ca3098)
- [Calisphere: Prescott Scott & Co. Foundry](https://calisphere.org/item/2bb815e83600ded34d81176af34da508/)
- [1869 San Francisco Directory (Union Iron Works)](https://library.sfgenealogy.org/directory/san-francisco-county-directory/1869/1869_168.pdf)
