# 长城杯 2025（第三届）· 决赛

> **本目录整理对象**：第三届「长城杯」网数智安全大赛（防护赛）暨第十九届 CISCN 创新实践能力赛 **总决赛**
> —— **2026-04-28，福建福州，第九届数字中国建设峰会期间**（150 队，8 小时）。
>
> 整理截止：**2026-12-13**。

---

## 一、届次核对（重要，勿混）

| 届次 | 总决赛时间/地点 | 峰会 | 对应仓库 |
|---|---|---|---|
| 第二届 | **2025-04-28**，福建福州 | 第八届数字中国建设峰会 | `CTF-Archives/2025-ccb-final` ← **注意：仓库名写 2025，但它是第二届，不是本目录对象** |
| **第三届** | **2026-04-28**，福建福州 | **第九届**数字中国建设峰会 | 无 CTF-Archives 官方仓库；题目散见各战队博客与 `C1oudfL0w0/CTF_Repo_2026` |
| 第四届 | 初赛 2026-12-27（尚未举行），半决赛/总决赛未公布 | — | 无 |

依据：
- <https://ccb.itsec.gov.cn/article/225> 第二届总决赛收官（2025-04-29，「4月28日，在第八届数字中国建设峰会期间…在福建福州举办」）
- <https://github.com/C1oudfL0w0/CTF_Repo_2026> 分区标题「第三届"长城杯"铁人三项赛 决赛（2026.04.28）」
- <https://ccb.itsec.gov.cn/article/274> 第四届通知（2026-11-13，初赛 2026-12-27）

**注意**：哈尔滨 2026-08-19~22 办的是第三届**作品赛**决赛（<https://ccb.itsec.gov.cn/article/272>），
与防护赛不是同一赛道。详见 `..\README.md`。

---

## 二、题目总表

官方未公开发布本届题量与分值表。下表由 `C1oudfL0w0/CTF_Repo_2026` 的附件清单 +
各公开题解反推，共 **15 项**（部分为同一题的不同叫法）。

| # | 题名 | 方向 | 解出数 | WP 完整度 | 附件 | 来源 |
|---|---|---|---|---|---|---|
| 1 | **JavaUnbound** | Web / Java 反序列化 | 未公开 | 完整 | 未获取（仓库内） | 0d000721999、c1oudfL0w0 |
| 2 | **protokms** | Pwn（渗透 PWN，glibc 2.35 堆） | 未公开 | **完整**（含完整 exp） | 未获取（仓库内 Pentest/） | 先知 92219 |
| 3 | **shop** / **CreditMarket** | Pwn（堆，glibc **2.43**） | 未公开 | **完整**（两篇独立题解互证） | 未获取（仓库内） | 先知 92081、foxmiao |
| 4 | **dumbcpp** / **UnityCore** | Reverse（Unity il2cpp + Themida） | 未公开 | **完整**（两篇互证，flag 一致） | 未获取 | Gypsophilazj、lrhtony |
| 5 | **game** | Pwn（逆向为主，seccomp 21 条） | 未公开 | 完整（作者未贴 flag） | 未获取 | 先知 92087 |
| 6 | **notjavaweb** | Web / Java（VM 解释器后门） | 未公开 | **完整**（本目录已跑通 exp 复现 flag） | 未获取 | 先知 92085、lrhtony |
| 7 | **QLwist** | Web / Node（vm 逃逸） | 未公开 | 摘要（**未解**，作者未给 payload） | 仓库 `server.js` | c1oudfL0w0 |
| 8 | **ISW** | 渗透（外网 + 内网横向） | 未公开 | 摘要（仅外网拿 flag，内网四目标未解） | 未获取 | c1oudfL0w0 |
| 9 | **web**（webaccess） | Web（PHP 站点 + `Time.html`） | 未公开 | 仅题目描述 | 仓库 gzip | C1oudfL0w0 |
| 10 | **iot** | IoT / 固件（设备文件系统） | 未公开 | 仅题目描述 | 仓库 gzip | C1oudfL0w0 |
| 11 | **应急响应 / 勒索病毒** | 应急响应（`*.enc` + 20 ETH 勒索信） | 未公开 | 仅题目描述 | 仓库 `attachment.zip` | C1oudfL0w0 |
| 12 | **ThemeSync** | Web（`docker.zip` 分卷） | 未公开 | 仅题目描述 | 仓库 `.7z.001~.004` | C1oudfL0w0 |
| 13 | **LatticeCNN** | AI / Crypto（`inputs.npy`/`outputs.npy`/`cipher.bin`） | 未公开 | 仅题目描述 | 仓库内 | C1oudfL0w0 |
| 14 | **leakage_task** | AI（分卷 `.7z.001~.023`） | 未公开 | 仅题目描述 | 仓库内 | C1oudfL0w0 |
| 15 | **Pentest/**（1.py / 1.txt / server） | 渗透 | 未公开 | 仅题目描述 | 仓库内 | C1oudfL0w0 |

### 计数

| 完整度 | 数量 | 题目 |
|---|---|---|
| **完整** | **6** | JavaUnbound、protokms、shop/CreditMarket、dumbcpp/UnityCore、game、notjavaweb |
| 摘要 | 2 | QLwist、ISW |
| 仅题目描述 | 7 | web、iot、应急响应/勒索、ThemeSync、LatticeCNN、leakage_task、Pentest |

> 「完整」= 有可复现的完整利用/逆向链条与关键常量；其中 **notjavaweb 的 exp 已在本目录实跑出 flag**。

---

## 三、各题落盘位置

```
决赛\
├─ README.md                                  ← 本文件
├─ GLIBC_2.41-2.43_堆机制变更札记.md            ← 本届两道堆题的公共前置知识
└─ 题目\
   ├─ JavaUnbound\JavaUnbound_WP.md
   ├─ protokms\protokms_WP.md + exp.py
   ├─ shop\shop_WP.md
   ├─ CreditMarket\CreditMarket_WP.md + exp.py
   ├─ dumbcpp\dumbcpp_WP.md
   ├─ UnityCore\UnityCore_WP.md                ← 与 dumbcpp 同题，别名目录
   ├─ game\game_WP.md + exp.py
   ├─ notjavaweb\notjavaweb_WP.md + exp.py     ← exp 已实跑复现 flag
   ├─ QLwist\QLwist_WP.md
   └─ ISW\ISW_WP.md
```

---

## 四、本届公开题解线索（公众号 / 博客 / 先知）

| 来源 | 类型 | 覆盖 | 链接 |
|---|---|---|---|
| 先知社区 · Eviden | 技术社区 | `notjavaweb` 完整 | <https://xz.aliyun.com/news/92085> |
| 先知社区 · 自然 | 技术社区 | `game` 完整 | <https://xz.aliyun.com/news/92087> |
| 先知社区 · 自然 | 技术社区 | `protokms` 完整 | <https://xz.aliyun.com/news/92219> |
| 先知社区 · 自然（GeekCmore） | 技术社区 | `shop`（glibc 2.43） | <https://xz.aliyun.com/news/92081> |
| 博客 · 0d000721999 | 个人博客 | `JavaUnbound` | <https://0d000721999.github.io/p/2026-ccb-final-wp> |
| 博客 · c1oudfl0w0（NISA-325Spark，第 58 名） | 战队博客 | `JavaUnbound`、`QLwist`（未解）、`ISW` | <http://c1oudfl0w0.github.io/blog/2026/04/28/CCB-3rd-决赛> |
| 博客 · lrhtony（二血） | 个人博客 | `notjavaweb`、`UnityCore` | <https://lrhtony.cn/2026/07/03/CCB-2026-Final> |
| 博客 · Gypsophilazj | 个人博客 | `dumbcpp`（=UnityCore） | <https://gypsophilazj.github.io/2026/07/17/2026长城杯决赛dumbcpp题目复现/> |
| 博客 · foxmiao | 个人博客 | `CreditMarket`（=shop）+ glibc 2.41~2.43 源码走读 | <https://foxmiao.fun/posts/ccb/2026-ccb决赛-creditmarket-wp高版本glibc学习/> |
| GitHub · C1oudfL0w0/CTF_Repo_2026 | 附件仓库 | 15 项附件清单 | <https://github.com/C1oudfL0w0/CTF_Repo_2026> |

**微信公众号线索**：未检索到专门发本届决赛 WP 的公众号。先知社区与个人博客是本届题解的主要载体
（先知 92081/92085/92087/92219 四篇均标注「长城杯决赛」）。

---

## 五、未获取清单

### 附件（全部未获取）

本届决赛**没有任何官方或镜像附件仓库**。`C1oudfL0w0/CTF_Repo_2026` 里的文件需本人 GitHub
账号 + 大文件分卷下载，本次整理未落盘。各题 `attachments\` 目录**均为空**，原因如实记录如下：

| 题名 | 应有附件 | 未获取原因 |
|---|---|---|
| JavaUnbound | jar / war | 无公开镜像 |
| protokms | `protokms` + `kms.proto` + `libprotobuf-c.so.1` + `app.jar` | 无公开镜像 |
| shop / CreditMarket | `shop` + `libc.so.6`（2.43） | 无公开镜像 |
| dumbcpp / UnityCore | Unity 工程（`GameAssembly.dll` + `global-metadata.dat`） | 无公开镜像 |
| game | ELF + libc | 无公开镜像 |
| notjavaweb | `movie-review-system-1.0.0.jar` + `payload.enc` + `traffic.pcap` | 无公开镜像 |
| QLwist | `server.js` | 无公开镜像 |
| web / iot / 勒索 / ThemeSync / LatticeCNN / leakage_task | 见上表 | 分卷压缩包，需登录下载 |

### 题解（7 项仅题目描述）

`web`、`iot`、`应急响应/勒索病毒`、`ThemeSync`、`LatticeCNN`、`leakage_task`、`Pentest/`
—— 截至 2026-12-13 未检索到任何公开题解。

### flag

除 `notjavaweb`（本目录 exp 实跑复现）、`dumbcpp`/`UnityCore`（两篇题解一致给出）外，
其余各题作者均**未在正文贴出 flag 字面值**。本整理一律标注「作者未贴，不臆造」，
不填任何推测值。

---

## 附录：`CTF-Archives/2025-ccb-final` 归属说明（**不是本阶段**）

该仓库标题为「2025年长城杯铁人三项赛（防护赛）总决赛赛题附件」，`README.md` 仅 7 行：

> 2025年长城杯铁人三项赛（防护赛）总决赛赛题附件 / 仓库中的 `whoami` 为应急响应题中的木马文件，
> 逆向分析它可得到 FLAG / 其它附件：见 Release

**它是第二届（2025-04-28）的附件，不属本目录（第三届 / 2026-04-28）**。判定依据：

- 官方 <https://ccb.itsec.gov.cn/article/225>：「4月28日，在**第八届**数字中国建设峰会期间，
  第二届…总决赛在福建福州举办」，100 支队伍、7 小时，一等奖 广州大学 / 南京邮电大学通达学院 / 合肥师范学院；
- <http://yxfzedu.com/article/12994>《Pwn-第二届"长城杯"…总决赛-Pwn方向部分题解》明写「今年
  **第二届**…总决赛，一共 4 道 pwn 题」，四题为 **interpreter / orw / ccb-dev / tiny_console**，
  其中 `binary = './ez_orw'` 正对应仓库资产 `pwn-ez_orw.zip`，`tiny_console` 对应 `pwn-tiny_console.zip`。

该仓库的 **11 项资产**（仅存档记录，**不要当作本届题目**）：

```
pwn-ez_orw.zip  pwn-tiny_console.zip
re-CrackMe.zip  re-hillr.zip  re-icrypt.zip  re-Time_Capsule.zip  re-vm_challenge.zip
web-Deprecated.zip  web-EzWebSite.zip  web-SolidRockMonitor.zip
whoami（应急响应木马文件）
```

第二届题解地址：<http://yxfzedu.com/article/12994>（含 interpreter / orw / ccb-dev 三题的完整 exp）。

### 第二届决赛 Pwn 四题技术要点（补充素材，作者只打出三道）

> 来源 <http://yxfzedu.com/article/12994>，附件网盘 <https://pan.baidu.com/s/1z5pnte8h803u9Chxbuwyvg?pwd=1234>。
> **属 2025 赛季（第二届），仅作届次比对与手法参考，不是本目录第三届的题目。**

| 题名 | 要点 |
|---|---|
| **interpreter** | add/delete/show 三功能堆题。`add` 的 `:title:…:subtitle:…` 解析存在**堆溢出**（`pay = b':title::subtitle:AAAABBBB'`）。重叠造法：`rm(0); rm(2); rm(3); pay = b':title:AAAAAAAAA:subtitle:A' + p32(0x601)`，再 `add(0x4F7*b'A')`，`show()` 从 `Data #8:` 泄 libc（`uu64(r(6)) - 0x3ebca0`），最后打 `__free_hook`。 |
| **orw** | 先去花指令；核心是 protobuf-c 的 `ProtobufCFieldDescriptor` 布局（`.data.rel.ro:0x4B20` 起）：`giaoid` id1 label3 type3 off `0x18`、`giaosize` id2 type3 off `0x20`、`giaocontent` id3 type `0x0F` off `0x28`、`giaotoken` id4 type `0x0F` off `0x38`。`elf_base = int(r(14),16) - 0x5000 - 8`；token 是 **RC4**（`xor_key = xor(x, b'T'*len(key))`，`data.giaotoken = xor(xor_key, key)`）；用 ALPHA3 生成可见字符 shellcode，`data.giaosize = 0x415411`、`data.giaoid = 0x114514`。 |
| **ccb-dev** | qemu PCI MMIO，映射 `/sys/devices/pci0000:00/0000:00:04.0/resource0`；index 无上限 → 改 `dprintf` 为 `system`。`libc_base = (read_p64() << 0x20) + x1 - 0x65140`、`system = +0x4f420`、`/bin/sh = +0x1b3d88`、`heap_addr = x1 + x2 + 0xce0 + 0x38`。 |
| **tiny_console** | 作者未解出，无技术要点。 |


> 同类命名陷阱：`CTF-Archives/CCB2026-Quals` 也**不是**防护赛，而是**独立的第六届京津冀蒙赛**，
> 已归入 `..\初赛\`。详见 `..\README.md` 第一、二节。

---

## 参考

1. <https://ccb.itsec.gov.cn/article/225> — 第二届总决赛收官（2025-04-29）
2. <https://ccb.itsec.gov.cn/article/274> — 第四届通知（2026-11-13）
3. <https://github.com/C1oudfL0w0/CTF_Repo_2026> — 第三届决赛附件清单
4. <https://xz.aliyun.com/news/92081> / <92085> / <92087> / <92219> — 先知四篇本届题解
5. <https://lrhtony.cn/2026/07/03/CCB-2026-Final> — 决赛部分 Writeup
6. <https://foxmiao.fun/posts/ccb/2026-ccb决赛-creditmarket-wp高版本glibc学习/> — CreditMarket + glibc 2.43
