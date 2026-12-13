---
赛事: 强网杯（第十届）
年份: 2026
阶段: 决赛
题目: （阶段总表）
方向: 综合
来源: 公开网络检索（详见文内来源清单）
抓取时间: 2026-12-13
完整度: 摘要
---

# 强网杯 2026（第十届）决赛 · 线下赛资料归档

> **一句话结论：决赛的公开题解不存在。** 本目录下 8 道题的记录全部来自一支参赛队（Daybreak / 武汉大学）
> 赛后发布的现场随笔，只有题名、解题片段与零散的利用线索，没有题面原文、靶机、exp 或 flag。
> 凡记录未提及的内容一律留空，**未作任何推测性补全、未造题、未造 WP**。

---

## 一、赛事基本信息

| 项 | 内容 |
|---|---|
| 赛事全称 | 第十届"强网杯"全国网络安全挑战赛 |
| 届次核对 | 第八届 = 2024、第九届 = 2025、**第十届 = 2026** |
| 阶段 | 决赛（官方称"线下赛"；线上赛对应"初赛"） |
| 时间 | 2026-11-28 09:00–17:00（第一天）+ 2026-11-29 08:00–11:00（第二天） |
| 地点 | 郑州高新区 · 网络安全科技馆 |
| 晋级规模 | 线上赛 3206 支战队 / 14196 人报名 → 32 支战队、125 名队员进入线下赛 |
| 赛制 | **首创「RW 现实破解 + AI-AWD 智能体对抗」混合赛制** |
| 总分构成 | RW 得分与 AI-AWD 得分**归一化后相加** |
| 冠军 | 0x300R（长亭科技 0x300 战队，队长 马新杰；AI-AWD 与 RW 双赛道第一） |
| 亚军 / 季军 | eee（腾讯） / ChinaTeleCom |
| 其他 | 清华 Redbud 蝉联一等奖；郑州商学院 R1LY 第 17 名（三等奖）；Daybreak（武汉大学）总分第 8、一等奖、RW 赛道第 2、AWD 第 32 |

### 1.1 两条赛道怎么打

**RW（现实破解，Real World）**
- 靶标是**真实软件/真实系统**（GitLab、MySQL、CMS、固件镜像、NFC 门禁等），不是为比赛写的玩具程序。
- 打完要在**演示台现场上台复现**，屏幕打出 `Hacked by <队名>` 才算数。
- 排队制：队伍打完本地利用后排队上台，主办方按队列叫号；本届第一天 **10:30 停止 RW 排队**。
- 一血（First Blood）单独通报，权重明显高于普通解。

**AI-AWD（智能体对抗）**
- 每队的 Agent 跑在主办方指定的 **VPS** 上，**不能直连靶机**，只能提交 **patch 包**。
- 每轮开始，靶机重置为「已应用最新 patch」的状态 —— 即修得对不对，下一轮就知道。
- Agent 访问大模型只能经**平台统一网关**，可调用五家国产模型：Qwen / Hy（混元）/ DeepSeek / GLM / Kimi。配额大致为：`qwen4-max` 约 2000 元 token/队、`qwen3.8-flash` 不限量、`Hy4` 不限量、DeepSeek / GLM / Kimi 各约 2000 元 token。
- 回合制零和：攻防分数在队伍间转移。

---

## 二、决赛题目总表

> **完整度说明**：`完整` = 有题面 + 完整解法 + exp/flag；`摘要` = 有真实现场技术片段但无题解主体；`仅题目描述` = 只有题名。
> 本阶段全部为 `摘要` —— 有题名和真实技术片段，但没有一道题有可复现的完整解法。

| 题名 | 方向 | WP 完整度 | 来源 | 现场关键信息 |
|---|---|---|---|---|
| GitLab | Web | 摘要 | Daybreak 现场记录 | 全场首个 RW 一血（六星战队）；AI 筛出 `CVE-2026-110264`，卡在堆布局 |
| happyCMS | Web | 摘要 | Daybreak 现场记录 | 多支强队现场挑战失败后由 Daybreak 拿一血；助其从第 32 名冲到第 3 |
| MySQL | Pwn | 摘要 | Daybreak 现场记录 | 裸打二进制通（「一个简单的栈迁移」），官方虚拟机环境复现不了 |
| Swall | 未标注 | 摘要 | Daybreak 现场记录 | 全场仅 2 解；队内用本地 Docmost 接力解出 |
| L0ckSlid3r | 硬件 / IoT（NFC） | 摘要 | Daybreak 现场记录 | VMWare 镜像 → qemu → 解包 aarch64 组件；4 次 NFC 读写卡交互；现场刷出计算器 |
| leak | Pwn（容器逃逸） | 摘要 | Daybreak 现场记录 | token 不可得时须 getshell 后容器逃逸；当日长时间零解，主办方中途改为「提供 token」 |
| BabyFS | Pwn（QEMU） | 摘要 | Daybreak 现场记录 | 本地 qemu 各种姿势均弹 shell，现场上台失败；当日零解 |
| revenge | 未标注 | 摘要 | Daybreak 现场记录 | 定位为「肯定能出但已被人打爆」，末段与 leak 一同拿下 |

**统计**：8 题 / 完整 0 / 摘要 8 / 仅题目描述 0；附件 0 字节（无任何题目附件公开）；exp 0 份；flag 0 个。

### 2.1 需要说明的不确定性

- **题名拼写以现场记录为准**。`L0ckSlid3r`、`Swall`、`revenge`、`BabyFS`、`happyCMS` 均为随笔原文写法，未与官方题面核对（官方题面未公开）。`L0ckSlid3r` 的中文译名「开锁大师」也来自该文。
- **方向归属为推断**，依据是文中描述的技术形态（如 L0ckSlid3r 涉及 NFC 读写与 aarch64 组件 → 归硬件/IoT；leak 明确提到容器逃逸 → 归 Pwn）。`Swall` 与 `revenge` 文中未透露任何技术形态，故标「未标注」。
- **8 题不等于决赛全部题目**。该文只提到作者所在队伍接触过的 RW 题；AI-AWD 赛道的靶机题目（每轮 patch 的那些）没有任何题名或细节公开。
- **`CVE-2026-110264` 与 GitLab 题的对应关系未经官方确认**，仅是参赛队 AI 筛出的候选。

---

## 三、逐题文件位置

```
决赛\
├─ README.md                                  ← 本文件
├─ 附件汇总\                                   ← 7 份公开材料原文（赛制/通稿/一手记录）
│   ├─ CrisQ_强网杯S10小记_一手现场记录.md       ← 唯一一手素材，8 题信息全部出自此处
│   ├─ 线下赛参赛手册_赛制.md
│   ├─ CN-SEC_决赛AI大乱斗_赛制解读.md
│   ├─ SecHub_决赛AI大乱斗_镜像.md
│   ├─ 长亭_夺冠通稿.md
│   ├─ 强网杯官网_赛程页.md
│   └─ 清华Redbud_一等奖报道.md
└─ 题目\
    ├─ GitLab\GitLab_WP.md
    ├─ happyCMS\happyCMS_WP.md
    ├─ MySQL\MySQL_WP.md
    ├─ Swall\Swall_WP.md
    ├─ L0ckSlid3r\L0ckSlid3r_WP.md
    ├─ leak\leak_WP.md
    ├─ BabyFS\BabyFS_WP.md
    └─ revenge\revenge_WP.md
```

各题 `attachments\` 目录均未创建 —— 因为没有任何附件可放。

---

## 四、公众号线索

> 检索 `advanced_search(engine=wechat)` 与 `engine=sogou` 均返回 `invalid response`（微信侧反爬），实际回落到 exa 引擎，
> 命中的全是**初赛**内容。以下为可确认存在但**正文未抓取**的公众号线索，按规范只记「标题 + 链接 + 公众号名」。

| 标题 | 链接 | 公众号 / 作者 | 说明 |
|---|---|---|---|
| 第十届强网杯网络安全大赛 WriteUp | https://mp.weixin.qq.com/s/mBugvetDOK4UPNaATsN05A | ourren（经 sec-wiki.com/news/33348 转载索引） | **初赛** WP 聚合，非决赛；sec-wiki 转载页已抓（1,551B） |

**决赛相关的公众号文章：未检索到。** 无任何公众号发布过第十届强网杯线下赛的题目或题解。

---

## 五、未获取清单

### 5.1 检索过的关键词（全部无决赛题解命中）

| 关键词 | 引擎 | 结果 |
|---|---|---|
| `强网杯 2026 决赛 writeup` | advanced_search / web_search | 仅初赛 |
| `第十届强网杯 线下赛 题解 决赛` | advanced_search | 仅初赛 |
| `强网杯 2026 决赛 RW 现实破解 题目` | advanced_search | 仅赛事通稿 |
| `强网杯 2026 AWDU 智能体对抗 writeup` | advanced_search | 仅赛制解读 |
| `强网杯 决赛 Daybreak RW 靶机 Gitlab 演示 writeup` | advanced_search | 命中 Cris.Q 随笔（唯一有效） |
| `强网杯 决赛 2026 游记 现场 赛题 智能体 patch` | web_search | 命中 Cris.Q 随笔 |
| `"强网杯" 2026 决赛 题解 pwn web reverse 线下 复盘` | advanced_search | 仅初赛 |
| `"happyCMS" OR "L0ckSlid3r" OR "Swall" 强网杯 writeup github` | web_search | 零命中 |
| `强网杯 决赛 "leak" "babyfs" mysql gitlab RW 题解` | web_search | 零命中 |
| `qiangwangbei 强网杯 S10 final 2026 challenges writeup ctf` | web_search | 零命中 |
| `强网杯 决赛 writeup` / `第十届强网杯 线下赛 wp` | advanced_search(engine=wechat)、engine=sogou | 引擎报反爬，回落 exa，仅初赛 |

### 5.2 检索过的站点（逐个实测）

| 站点 / 仓库 | 检查方式 | 结果 |
|---|---|---|
| GitHub `CTF-Archives/2026-qwbs10-finals` | GitHub API | **404 不存在** |
| GitHub `CTF-Archives/2026-qwbs10-final` | GitHub API | **404 不存在** |
| GitHub `CTF-Archives/2026-qwbs10` | GitHub API | **404 不存在** |
| GitHub `CTF-Archives` 组织全量 | org repos API | 仅 8 个仓库：`2026-qwbhy-iov-security`、`2026-qwbs10-quals`、`2025-qwbs9-final`、`2024-qwb-qsnxbs`、`2024-qwbs8`、`2023-qwbS6qsn`、`2023-qwbs7` 等 —— **有 quals 无 finals** |
| GitHub 代码搜索 `qwbs10 OR 强网杯 2026`、`强网杯 in:name,description,readme` | GitHub search API | 无决赛仓库 |
| GitHub `Des-CTF-Knowledge` | tree API | 403 |
| lrhtony.cn | sitemap（44 篇） | 最新 2026-07-03 CCB-2026-Final，**无强网杯 2026** |
| xia0ji233.pro | sitemap（415 篇） | 2026 年仅 4 篇腾讯赛事；强网杯最新为 2025-11-26 `qwb2025_final`；直连 `/2026/12/01/qwb2026_final/` 返回 **404** |
| blog.littflower.top | sitemap（60 篇） | 最新 `Qwb-2025-final-Writeup`、`dicectf2026`，无 2026 强网杯决赛 |
| mu2he.me / coder.lufer.cc / hehaowen.com.cn / rocketma.dev / flyyy.top | sitemap | 均只有初赛内容 |
| bbs.kanxue.com（看雪） | 站内搜索 + `site:` | 强网杯相关全是 2024/2025 届 |
| CTFtime API | 2026-11 区间查询 | 无 qwb 2026 条目（仅 2025 `Qiangwang Challenge on Cyber Mimic Defense Finals` id=2999） |
| sec-wiki.com | news/33348 | 初赛 WP 索引，非决赛 |
| xz.aliyun.com | 站内检索 | 仅《2026强网杯部分题目题解》——**初赛** 22 题 |
| qiangwangbei.com（官网） | 抓取 | 只有赛程/榜单/通稿，**无题目、无题解** |
| secrss.com / cn.chinadaily.com.cn / cn-sec.com | 抓取 | 只有收官报道与赛制解读 |

### 5.3 确认拿不到的东西

- [ ] **决赛全部题面**（含 AI-AWD 赛道靶机题名）——官方从未公开
- [ ] **决赛靶机 / 镜像 / 附件**——官方从未公开（RW 靶标是真实软件，涉版权与安全）
- [ ] **决赛 exp / PoC / patch**——参赛队均未公开代码
- [ ] **决赛 flag**——动态 flag，赛后即失效
- [ ] **官方榜单明细**（逐队逐题得分）——官网只公布名次
- [ ] **8 题的官方题名核对**——无法核对，题名均来自参赛队随笔

### 5.4 唯一有效来源（一手）

**Cris.Q《强网杯 S10 小记》** — https://blog.crisq.top/blog/qwb_s10
- 发布：2026-12-02，阅读时长约 22 分钟
- 作者身份：Daybreak 战队（武汉大学）队员，线下赛总分第 8、一等奖、RW 赛道第 2、AWD 第 32
- 已抓全文 17,823 字节 → `附件汇总\CrisQ_强网杯S10小记_一手现场记录.md`
- 这是目前**全网唯一**披露第十届强网杯决赛具体题名与解题过程的公开材料。本目录 8 道题的全部信息均出自该文，无第二来源可交叉验证。

### 5.5 该文披露的赛程细节（可佐证赛制）

- 第一天 **10:30 停止 RW 排队**，队伍必须在此时点前决定打哪道题。
- **11:00 屏蔽器停止作用**（现场信号管制）。
- 第一天上午至少 **10 支队伍的 Agent 没能正常起来**（AI-AWD 侧的平台问题）。
- 第一天下午长时间 **leak / BabyFS 双题零解**，连 eee、长亭都挑战失败，主办方随后通知「leak 将提供 token」。
- Daybreak 的名次轨迹：第 32 名 →（happyCMS + MySQL 双解）→ 第 3 名 →（Swall）→ 第 2 名 → 最终第 8 名。

---

## 六、给后续整理者的建议

1. 决赛题解**短期不会出现**。RW 靶标是真实商业软件（GitLab、MySQL），公开题解等于公开 0day，队伍与主办方都不会发。
2. 若日后要补，值得盯的只有两个方向：① 参赛队（0x300R / eee / ChinaTeleCom / Redbud / Daybreak）队员的个人博客；② 主办方赛后可能放出的**官方题解 PDF 或复盘直播**（往届第八、九届曾有过）。
3. 本届 AI-AWD 赛道是首届，其**赛制本身**（Agent 跑 VPS、只能提交 patch、每轮重置靶机、五模型网关配额）比题目更有归档价值，相关材料已收进 `附件汇总\`。
