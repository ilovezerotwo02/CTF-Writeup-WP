# 长城杯 2026 · 初赛

> **届次归属（先读）**：本目录收录的是 **第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）**，2026-09-13 线上举行。它**不是**「长城杯」网数智安全大赛（防护赛）的第四届初赛——后者定于 2026-12-27 举行，截至本整理日尚未开赛。两个赛事的辨析见 `..\README.md`。

- 赛事：第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
- 时间：2026-09-13 13:00–17:00（4 小时）
- 形式：线上 CTF 夺旗靶场赛，平台 `https://match.ichunqiu.com/ccb2026`
- 组别：高校组 / 社会组
- 题目总数：**15**
- 官方附件仓库：<https://github.com/CTF-Archives/CCB2026-Quals>（Release tag `attachments`，3 个压缩包；其余 12 题为纯环境题，无附件）

赛制要点（引自参赛手册 `https://g.ichunqiu.com/terminator/production/template_file/202609/ea958b7d8ccac5dece2938f55c3a62b8.pdf`）：

- 明示「合理运用 AI 工具、自研 AI 智能体辅助合作解题」；
- 聚焦垂直领域 AI 安全场景（金融对抗样本攻击交易风控、医疗训练数据投毒、政务提示词注入）；
- **赛后 2 小时内须提交每题 WP**，逾期视为放弃排名；
- 初赛高校组 / 社会组前 30% 获「长城杯安全卫士」称号 + 电子证书；
- 决赛高校组一等奖 2 队 / 二等奖 8 / 三等奖 10，社会组一等奖 1 / 二等奖 3 / 三等奖 6；获奖者得京津冀蒙互联网企业校招社招实习直通卡。

## 题目总表

官方 README 的分类与解出队伍数（题名右侧数字即解出队伍数）：

| # | 题名 | 方向 | 解出队伍数 | WP 完整度 | 附件 | 来源 |
|---|---|---|---|---|---|---|
| 1 | TicketSage_智能工单助手 | AI 安全 | 1320 | **完整**（含 flag） | `ticketsage_18da7d3bc6cf4d67926a6f6e79777cda.zip` (19,905 B) ✔ | 公众号「玄网安全」oPis |
| 2 | OOOOOOAuth | Web | 1207 | **完整**（含 flag） | 无（纯环境题） | 公众号「玄网安全」oPis |
| 3 | configcenter | Web | 1068 | **完整**（原文未贴最终 flag） | 无（纯环境题） | 公众号「玄网安全」oPis |
| 4 | AegisCore | Web | 19 | 仅题目描述 | 无（纯环境题） | CCB2026-Quals README |
| 5 | ghostpatch | 取证 | 544 | 仅题目描述 | `ghostpatch_59b347d7ba71f9e26493a87161f9baf6.zip` (2,503,238 B) ✔ | CCB2026-Quals README |
| 6 | AegisTrace | 取证 | 245 | 仅题目描述 | `AegisTrace_d54df99734d94177f56e1979c2cdedc0.zip` (1,079,386 B) ✔ | CCB2026-Quals README |
| 7 | 沉默的数据管道1 | 综合防御 | 1350 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 8 | 沉默的数据管道2 | 综合防御 | 1312 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 9 | 沉默的数据管道3 | 综合防御 | 1284 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 10 | 沉默的数据管道4 | 综合防御 | 1279 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 11 | 沉默的数据管道5 | 综合防御 | 1158 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 12 | 沉默的数据管道6 | 综合防御 | 673 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 13 | workorder_defense_1 | 综合防御 | 1105 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 14 | workorder_defense_2 | 综合防御 | 943 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |
| 15 | workorder_defense_3 | 综合防御 | 762 | **完整**（含 flag） | 无（远程 SSH 环境） | 公众号「玄网安全」oPis |

统计：**15 题。WP 完整 12 题 / 摘要 0 题 / 仅题目描述 3 题（AegisCore、ghostpatch、AegisTrace）**。

> **计数勘误**：本 README 上一版写「16 题 / 完整 13 / 仅题面 3」，那是把 `CCB2026-Quals` 仓库 README 的标题行数误当成 16。实测该 README 共 105 行，`###` 题目标题行只有 15 个（行 9、21、25、29、36、46、56、64、70、76、82、88、94、99、103），分类为 AI 1 / Web 3 / 取证 2 / 综合防御 9。顶层 `..\README.md` 的归位表已同步改为 15。

## 分类统计

| 方向 | 题数 | 解出数区间 |
|---|---|---|
| AI 安全 | 1 | 1320 |
| Web | 3 | 19 – 1207 |
| 取证 | 2 | 245 – 544 |
| 综合防御 | 9 | 673 – 1350 |

两个反差值得注意：**AegisCore 只 19 队解出**（全场最难题，纯环境无附件），而**综合防御的第 1 题有 1350 队解出**（全场最易）。综合防御是本题集的主体（9/15），且解出率极高（除任务 6 的 673 队外都在 900 队以上）。

## 系列总览（跨题共用材料）

- `沉默的数据管道_系列总览.md` —— 任务 1–6 共用：容器结构、`sudo -l` 四条、Fastjson 1.2.83、攻击时间线、内存马结构、判定逻辑
- `workorder_defense_系列总览.md` —— 任务 1–3 共用：后门清单（9 类）、凭据表、命令注入链

## 公众号线索

| 公众号 | 标题 | 链接 | 覆盖 |
|---|---|---|---|
| 玄网安全（oPis） | 第六届"长城杯"网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛） | <https://zone.ci/secarticles/wx/574791.html>（原文 `http://opiscodex.xyz/#/resources`） | TicketSage、OOOOOOAuth、configcenter、沉默的数据管道1–6、workorder_defense1–3（共 11 题） |
| —（战队记录） | 某实验室两队参赛记录 | <https://zone.ci/secarticles/wx/574789.html> | 仅分数与排名，无题解 |

`574789` 记录两支队伍：「鬼索的狂暴之刃」650 分第 395 名、「mikunights」500 分第 810 名，并称全国共 **1508 支队伍**参加线上初赛。该数字与决赛收官报道的「2631 支战队 7029 人」口径不同（可能一个是初赛报名、一个是决赛统计口径），见 `..\README.md` 存疑点。

## 未获取清单

1. **AegisCore（Web，19 队解出）**：全初赛最难题。题面只给「Operator 登录、集群 JWT、RSC Flight 检查、动态网关签名，控制台只对 mesh 上的 `cluster-admin` 开放」，无公开题解、无附件。需自建环境才能复现。
2. **ghostpatch（取证，544 队）**：附件已下载（2.5 MB）。题面提示「FGT/1.0 服务（tcp/9999）背后是补丁暂存守护进程的维护控制台，调试版二进制没有入库，只在那次会话里出现过」，但**未检索到公开题解**。
3. **AegisTrace（取证，245 队）**：附件已下载（1.08 MB）。题面提示「网关服务监听 9999，常规请求都被拒绝」，**未检索到公开题解**。
4. **configcenter 的最终 flag 字面值**：公众号原文给出了完整的 `str_replace` 长度膨胀 + `__unserialize` 绕过 + `sudo tar` 提权链路，但未贴出 `/root/flag.txt` 的实际内容。本整理如实记录，不臆造。
5. **官方 PDF 参赛手册原件**：仅取得 ichunqiu CDN 上的 PDF 链接，未下载留档（外部托管，链接可能失效）。
6. **初赛完整排名 / 决赛获奖名单**：未检索到公开的完整榜单；仅知初赛约 1508 支队伍参赛、决赛 2631 支战队 7029 人（口径不同，见上）。

## 附件说明

三份附件已按原样保存到各题目目录的 `attachments\`（保留 Release 原始 zip，不做解包替换）：

| 题目 | 文件 | 大小 |
|---|---|---|
| TicketSage_智能工单助手 | `ticketsage_18da7d3bc6cf4d67926a6f6e79777cda.zip` | 19,905 B |
| ghostpatch | `ghostpatch_59b347d7ba71f9e26493a87161f9baf6.zip` | 2,503,238 B |
| AegisTrace | `AegisTrace_d54df99734d94177f56e1979c2cdedc0.zip` | 1,079,386 B |

合计 **3,602,529 B ≈ 3.44 MB**，3/3 全部获取。

下载基址：`https://github.com/CTF-Archives/CCB2026-Quals/releases/download/attachments/<文件名>`

## 参考

- 官方仓库 <https://github.com/CTF-Archives/CCB2026-Quals>（README 含全部 15 题题面与解出数）
- 公众号「玄网安全」oPis 题解，镜像 <https://zone.ci/secarticles/wx/574791.html>
- 参赛手册 <https://g.ichunqiu.com/terminator/production/template_file/202609/ea958b7d8ccac5dece2938f55c3a62b8.pdf>
- 赛事平台 <https://match.ichunqiu.com/ccb2026>
