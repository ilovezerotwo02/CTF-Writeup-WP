# 长城杯 2025 年度 · 第三届「长城杯」网数智安全大赛（防护赛）资料总览

> **整理对象**：第十九届全国大学生信息安全竞赛（创新实践能力赛）暨**第三届**「长城杯」网数智安全大赛（防护赛）整个赛季（2025-12 ~ 2026-04）。
> **抓取/整理时间**：2026-12-13。
> **本目录按赛季归档**，赛季起始于 2025-12-28 初赛，故三个阶段都放在 `2025\` 下（官方仓库命名也是 `2025-CCB-CISCN-*`）。

---

## 一、三阶段索引

| 阶段 | 日期 / 地点 | 形式 | 题目数 | 完整 | 摘要 | 仅题面 | 附件 | 目录 |
|---|---|---|---|---|---|---|---|---|
| **初赛** | 2025-12-28，线上 | CTF 解题（6 方向） | **32** | 17 | 3 | 12 | **17/17 已获取**（77.99 MB） | [`初赛\`](初赛/README.md) |
| **半决赛** | 2026-03-22，六赛区线下同步 | **AWDP**（攻防对抗）+ ISW | **8** | 8 | 0 | 0 | **9/10**（缺 `wso2.zip`） | [`半决赛\`](半决赛/README.md) |
| **总决赛** | 2026-04-28，福建福州（第九届数字中国建设峰会期间） | CTF 解题 + AWDP + 综合渗透 | **15** | 6 | 2 | 7 | **0/15**（无官方仓库） | [`决赛\`](决赛/README.md) |

合计 A 线题目 **55 项**，WP 完整 31 / 摘要 5 / 仅题目描述 19。

另有一个**不属于本 A 线赛季**的目录：

| 目录 | 内容 | 说明 |
|---|---|---|
| [`B线-第五届京津冀蒙\`](B线-第五届京津冀蒙/README.md) | 第五届「长城杯」京津冀蒙初赛 5 题（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1），WP 完整 5/5，附件 4 图 1.17 MB | **B 线，与 CISCN 独立**。因源文件 `第五届长城杯.md` 放在 `长城杯\2025\` 下而就地归档，单独成目录以免与 A 线第三届初赛 32 题混淆 |

赛区（半决赛）：辽宁 / 浙江 / 湖北 / 广东 / 重庆 / 陕西，各赛区前 25 名共 150 队进总决赛。
初赛规模：804 所高校、4150 支队伍、逾万人。总决赛：150 队、8 小时。

---

## 二、届次辨析（必读，这里最容易出错）

「长城杯」在 2025–2026 年横跨**两条完全独立的赛事线**，且防护赛的**届次与年份错位**：

| | A 线：长城杯·网数智安全大赛（**防护赛**） | B 线：长城杯·网络安全大赛暨**京津冀蒙**网络安全技能竞赛 |
|---|---|---|
| 主办 | 中国信息安全测评中心 + 教育部网络空间安全专业教学指导委员会 | 京津冀蒙四省市网信办 + 教委 |
| 与 CISCN 关系 | **与「全国大学生信息安全竞赛·创新实践能力赛」合并举办**，同一场比赛两个名字 | 与 CISCN 无关 |
| 届次口径 | 第二届 = 2024（第十八届 CISCN）<br>**第三届 = 2025-12 ~ 2026-04（第十九届 CISCN）← 本目录**<br>第四届 = 2026-12 ~（第二十届 CISCN） | 已至第六届（2026） |
| 2025 年内发生的阶段 | 第二届半决赛(2025-03)、第二届总决赛(2025-04-28)、**第三届初赛(2025-12-28)** | 第五届初赛(2025-09) |

### 归属判定与依据

1. **本目录 = 第三届（赛季 2025-12 起）**。依据：官方初赛 README 标题即「第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届"长城杯"网数智安全大赛（防护赛）初赛」，仓库名 `CTF-Archives/2025-CCB-CISCN-Quals` 用的是**赛季起始年**。
2. **`2025-CCB-CISCN-Semis`（easy_time / wso2 / IntraBadge / MediaDrive / minidb / easy_rw_revenge / UpNodeTrap / catchme）= 第三届半决赛（2026-03-22）**。依据：hatchet《CISCN2025 x 第三届长城杯 半决赛团队题解》(2026-03-30)、seyedog《2026 CISCNx长城杯半决赛复盘》(2026-04-02) 均明确写「第三届」且题目名完全对应。
3. **CSDN《CISCN && 长城杯 2025半决赛 Pwn-typo wp》与公众号 NKPlayers《2025 CISCN&CCB Half-Final WP》属第二届（2025-03），不是本届**。这两篇的题名（typo / rng-assistant / ccfrum / Prompt / post-quantum / TimeCapsule）与第三届 8 题无一重合。已在 `半决赛\README.md` 中作为**旁证线索**记录，不计入本题表。
4. **`CTF-Archives/2025-ccb-final` 属第二届总决赛（2025-04-28 福州）**，题名 ez_orw / tiny_console / CrackMe / hillr / icrypt / Time_Capsule / vm_challenge / Deprecated / EzWebSite / SolidRockMonitor，与本届决赛 15 项完全不同。归属说明写在 `决赛\README.md` 附录。
5. **`CTF-Archives/CCB2026-Quals` 属 B 线第六届京津冀蒙初赛（2026-09-13）**，不是 A 线第四届初赛。已归入 `..\2026\初赛\`。
6. **本地笔记 `第五届长城杯.md`（战队 WanTzz，排名 289）属 B 线第五届（2025-09 京津冀蒙），不是 A 线第三届初赛**。依据：其 5 题（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1）与 A 线初赛 32 题**无一重合**，方向体系（web / AI / 数据安全）也与官方六分类不同。原文件标题保留不改，内容归入 `B线-第五届京津冀蒙\`，详见该目录 README 第一节。
7. **哈尔滨 2026-08 办的是第三届「作品赛」决赛**（哈工大，8 月 20–22 日；另有报道写 19–22 日），与防护赛不是同一赛道，本目录不收录。

> 勘误：`..\2026\README.md` 第六节把本届初赛写成「34 题」，实为 **32 题**（官方 README 共 3380 字节，`###` 题目标题行 32 个：AI 2 / PWN 6 / Web 11 / 密码学 3 / 流量分析 6 / 逆向 4）。以本目录 `初赛\README.md` 为准。

---

## 三、目录结构

```
长城杯/2025/
├── README.md                          ← 本文件
├── 初赛/
│   ├── README.md                      ← 题目总表 / 完整度 / 附件分发表 / 未获取清单 / 公众号线索
│   ├── _order.json                    ← 生成用题目表
│   └── 题目/<题名>/
│       ├── <题名>_题目.md              ← 官方题面（YAML 头 + 原文引用）
│       ├── <题名>_WP.md                ← 题解（YAML 头 + 分析/步骤/exp/flag/参考）
│       └── attachments/                ← 官方附件原文件（zip 原样保存，不解包后只留结果）
├── 半决赛/
│   ├── README.md
│   └── 题目/<题名>/ { <题名>_WP.md, exp.py, attachments/ }
├── B线-第五届京津冀蒙/            ← 非本 A 线赛季，见第二节
│   ├── README.md
│   ├── 附件汇总/                  ← 不属单题的总览截图
│   └── 题目/<题名>/ { <题名>_题目.md, <题名>_WP.md, attachments/ }
├── 决赛/
│   ├── README.md
│   ├── GLIBC_2.41-2.43_堆机制变更札记.md
│   └── 题目/<题名>/ { <题名>_WP.md, exp.py }
├── _repos/                            ← 只读素材（官方仓库 README、抓取的 html/md 原文、解压 staging）
└── _tools/                            ← 整理脚本（见第五节）
```

**YAML 头字段固定 8 项**：赛事 / 年份 / 阶段 / 题目 / 方向 / 来源 / 抓取时间 / 完整度。
`完整度` 取值只有三种：`完整` / `摘要` / `仅题目描述`。无公开题解的题正文明确写「公开题解未检索到」，**不臆造步骤、exp、flag**。

---

## 四、素材来源与可信度

### 官方（题面基准）

| 来源 | 用途 | 状态 |
|---|---|---|
| `CTF-Archives/2025-CCB-CISCN-Quals` | 初赛 32 题官方题面（`题名 \| 解出数` + `>` 引用描述） | ✔ 已 clone，README 3380 B |
| `CTF-Archives/2025-CCB-CISCN-Semis` | 半决赛 8 题官方「攻击描述 / 防御描述」 | ✔ 已 clone，README 4247 B |
| `CTF-Archives/2025-CISCN-Finals` | 总决赛 15 项题面（CTF 两天 / AWDP / 综合渗透） | ✔ 经 API 取 README（git clone 被 reset） |
| `ccb.itsec.gov.cn` | 赛程、赛区、晋级、获奖 | ✔ 只发公告，不发题目/WP |
| 初赛 release `attachments.zip` | 17 个题包 | ✔ 81,641,704 B，sha256 `ca3574d806e7c9f4ef6f38643a86de94abea3227172bbf35fba1110a36ebdf68` |

### 题解（全部真实抓取，逐篇转 Markdown）

| 阶段 | 主要来源 |
|---|---|
| 初赛 | luoy.ing（落樱）、blog.moling.ink（墨凌）、c1oudfl0w0.github.io、chuzoux.top、cnblogs/Havoc、sunnyhmz.top（VMw@r3）、aristore.top、moyuin.top、蚁景网安实验室（yijinglab）—— 共 9 站 |
| 半决赛 | 先知 91812（frank1q22，三道 Web）/ 91820（endowment）/ 91823（BR）/ 91852（follycat，wso2）/ 91900（hellor，四道 Pwn）、博客园 Alexander17（五道 Pwn）、博客园 seyedog、blog.chaomixian |
| 总决赛 | 先知 92081 / 92085 / 92087 / 92219、博客 0d000721999、c1oudfl0w0（NISA-325Spark 第 58 名）、lrhtony（二血）、Gypsophilazj、foxmiao、mcitd、ctfiot、zone.ci |

**未采信的素材**（记录在此以免后续重复踩坑）：

- `wx_0psu3.md`（公众号文章 `mp.weixin.qq.com/s/Ygg4bm9y27vskWyxFR2vOw`）：抓下来 17682 字节但正文被微信风控拦成乱码，转出仅 44 字符，**无内容可用**，只留标题+链接。
- `blog.hatchet.top/posts/10f10d14.html`《CISCN2025 x 第三届长城杯 初赛题解》：页面 29425 字节，正文只有「# 题解」「# 心里话」两个空标题，**无实质内容**。
- `www.n0o0b.com/archives/1734345498702`：返回 0 字节。
- `www.huoya.work/bk/index.php/archives/571/`：返回 16 字节，拒抓。
- CSDN 全站有 JS 反爬（2137 字节混淆壳），已写 `_tools/csdn_deob.py` 复现其 `https_ydclearance` Cookie 生成算法并带 Cookie 重抓成功（373234 字节）。

---

## 五、工具脚本（`_tools\`）

| 脚本 | 作用 |
|---|---|
| `html2md.py` | 抓下来的文章页 → Markdown。v2 修掉「行号 gutter 列被转成表格、行号数字串粘进代码」和「`<br>` 换行被 `get_text()` 吞掉导致整段代码挤一行」两个缺陷（v1 备份在 `html2md_v1_backup.py`） |
| `check_md.py` | 检测转换产物里的代码块污染（gutter 粘连 / 代码被塞进表格单元格） |
| `csdn_deob.py` | 复现 CSDN 反爬 JS 的 Cookie 生成算法 |
| `build_quals.py` | 读官方 README 抽题面 + 按 (源文件, 起行, 止行) 切片拼接多来源 WP → 生成初赛 32 个题目录；站内根相对链接自动补站点前缀 |
| `patch_yijing.py` / `patch_slices_v2.py` | 给 `build_quals.py` 增量打补丁（新增蚁景源；html2md v2 重转后的行号迁移） |
| `verify_att.py` | 校验各题 `attachments\` 的 zip 完整性与总量 |
| `fix_quals_readme.py` | 修正初赛 README 的附件获取路径描述与总量 |

> 改 `build_quals.py` 必须用 python 读写 + `assert old in text` 校验，**不要用 PowerShell 直接编辑**（`SITES` 里有含中文的行，PS 会按 GBK 破坏 UTF-8 编码）。

---

## 六、全局未获取清单

| 项 | 原因 |
|---|---|
| **初赛 12 题零公开题解** | 欺诈猎手的后门陷阱、robo、easy_rw、minihttpd、smart_home、RediShell、JavaSql、complexweb、Easy_search、hjppx、Eternum、vvvmmm。多引擎（Bing / Baidu / sogou / wechat / anysearch）+ GitHub 检索均无 |
| **初赛 3 题仅有摘要** | 0o0o0o0o0（作者未做完）、AI_WAF（只到思路）、Deprecated（作者只记录失败尝试） |
| **`wso2.zip`**（半决赛） | 唯一缺失附件，多次下载 0 字节；内层两层加密压缩（密码见题面） |
| **wso2 的可运行 exp** | 公开题解只到方法层（SOAP 管理接口 + H2 文件读写），无 payload |
| **MediaDrive 的 cnext-exploit 实战参数** | CVE-2024-2961 原理与溢出字节已记录，作者未贴本题具体堆风水偏移 |
| **总决赛 15 项全部附件** | 无官方仓库，只在 `C1oudfL0w0/CTF_Repo_2026` 分卷，需登录 + 大文件分卷下载，本次未落盘 |
| **总决赛 7 项题解** | web、iot、应急响应/勒索病毒、ThemeSync、LatticeCNN、leakage_task、Pentest/ 无任何公开题解 |
| **各阶段 flag 字面值** | 除初赛多题、决赛 notjavaweb（本方实跑 exp 验证）、dumbcpp/UnityCore（两篇题解一致）外，作者多未贴，**一律不臆造** |
| **公众号原文正文** | 微信侧多篇只能拿到标题+链接（风控拦正文），已逐条记入各阶段 README 的「公众号线索」表 |

---

## 七、相邻目录

| 目录 | 内容 |
|---|---|
| `..\2024\` | 第二届（2024 赛季）：初赛 24 题 / 半决赛 / 决赛，含 `2025-ccb-final` 对应的第二届总决赛 |
| `B线-第五届京津冀蒙\` | 第五届「长城杯」京津冀蒙初赛（2025-09）5 题，非本 A 线赛季 |
| `..\2026\` | 2026 年内发生的阶段：B 线第六届京津冀蒙初赛（15 题，完整内容在此）+ 第三届半决赛/总决赛**索引桩**（主档在本目录）+ 第四届初赛赛制记录（2026-12-27，尚未举行） |
