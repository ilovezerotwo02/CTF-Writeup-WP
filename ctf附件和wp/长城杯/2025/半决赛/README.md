# 长城杯 2025（第三届）· 半决赛

> **届次归属（先读）**：本目录按**赛季**归档（赛季起始年 2025-12），收录的是 **第三届「长城杯」网数智安全大赛（防护赛）半决赛**，2026-03-22 举行。它属于「第三届」（2025-12 至 2026-04 赛季）而非「第四届」。第四届（初赛 2026-12-27）的半决赛时间官方尚未公布。届次辨析见 `..\README.md`。

- 赛事：第三届「长城杯」网数智安全大赛（防护赛）· 第十九届 CISCN 创新实践能力赛
- 时间：2026-03-22
- 形式：线下，六大赛区同步（辽宁 / 浙江 / 湖北 / 广东 / 重庆 / 陕西）
- 晋级：各赛区前 25 名，共 150 队进总决赛
- 赛制：**AWDP**（Attack With Defense Plus）—— 攻防对抗，每题同时给「攻击描述」与「防御描述」，既要打对手也要修自己
- 题目总数：**8**
- 官方附件仓库：<https://github.com/CTF-Archives/2025-CCB-CISCN-Semis>（Release tag `attachments`，10 个 zip，含 1 个打补丁流程演示包 `update_demo`）

## 题目总表

| 题名 | 方向 | 解出数 | WP 完整度 | 附件 | 来源 |
|---|---|---|---|---|---|
| easy_time | Web（Flask + Apache/PHP） | 未公布 | **完整**（含 exp） | `easy_time.zip` ✔ 38,320 B | 一手源码核对 + 先知 91812、chaomixian、endowment |
| wso2 | Web（Java / SOAP / H2） | 未公布 | **完整**（无 exp，原理链完整） | `wso2.zip` ✘ 未下全 | 先知 91852（follycat） |
| IntraBadge | Web（Flask + Redis + Jinja2） | 未公布 | **完整**（含 exp） | `IntraBadge.zip` ✔ 7,125 B | 一手源码核对 + 先知 91812 |
| MediaDrive | Web（PHP / iconv） | 未公布 | **完整** | `MediaDrive.zip` ✔ 8,909 B | 先知 91812、91823（BR） |
| minidb | Pwn | 未公布 | **完整**（含 exp，两套解法） | `minidb.zip` ✔ 926,240 B | 先知 91900（hellor）+ Alexander17 |
| easy_rw_revenge | Pwn | 未公布 | **完整**（含 exp，两套解法） | `easy_rw_revenge.zip` ✔ 1,078,870 B | 先知 91900 + Alexander17 |
| UpNodeTrap | Pwn/Web（Node） | 未公布 | **完整**（含 exp） | `UpNodeTrap.zip` ✔ 43,048,255 B | 一手源码核对 + Alexander17、seyedog |
| catchme | Pwn | 未公布 | **完整**（含 exp，两套解法） | `catchme.zip` ✔ 861,972 B | 先知 91900 + Alexander17 |

统计：**8 题，WP 完整 8 题 / 摘要 0 / 仅题目描述 0**。

> 修正记录：本 README 上一版统计为「完整 3 / 仅题目描述 5」，那一版是在只抓到先知 91823/91852/91900 三篇时写的。本轮补齐了先知 91812（三道 Web 全文）、博客园 Alexander17（五道 Pwn 全文）、seyedog、chaomixian、endowment，并下载解包 `easy_time.zip` / `IntraBadge.zip` / `UpNodeTrap.zip` / `MediaDrive.zip` 逐行核对源码，八题全部升到「完整」。

AWDP 赛制不公布每题解出队伍数（按轮次积分排名），故「解出数」列统一记「未公布」。

## 各题题面（官方原文）

### Web

**easy_time**
> 攻击描述：你明白时间的真谛吗
> 防御描述：你明白时间的真谛吗

**wso2**
> 攻击描述：wso2 系统中在连接 h2 时存在一定的安全隐患，SOAP 接口导致了安全问题，环境启动需 2-3 分钟，请耐心等待。
> （压缩包解压第一层密码：`Huidanglingjueding,yilanzhongshanxiao.202603.Huidanglingjueding,yilanzhongshanxiao.202603`，第二层密码：`31abbb0409f31a1d9369d89f70e32594`）
> 防御描述：系统在执行数据库连接测试时，对用户提供的 SQL 语句缺乏安全校验。攻击者可以利用数据库特性执行恶意语句（记得考虑无回显情况）。**修改单一 jar 文件即可**，避免修改过多导致容器启动超时。

**IntraBadge**
> 某企业开发了一套用于内部员工展示的"徽章卡片系统"，员工可自定义展示模板并填写头像 URL，由系统自动抓取并缓存头像资源后进行页面渲染。在开发阶段，为了便于调试与快速上线，部分模板渲染与资源抓取功能未进行严格安全限制。

**MediaDrive**
> 某企业内部部署了一套媒体管理后台 MediaDrive，用于员工上传、预览和管理各类媒体文件。系统支持文件编码兼容转换功能，以便处理来自不同地区与旧系统的文件名。然而，近期安全团队在例行巡检中发现，该系统在处理用户偏好、文件路径转换以及文件预览时存在潜在安全风险。

### Pwn

**minidb**
> 攻击描述：A minidb system
> 防御描述：提交的补丁必须遵循最小改动原则，只允许对漏洞相关位置进行必要修复，不得进行通防、重构或绕过式修改。补丁后的程序文件必须与原始文件长度一致，且二进制层面的改动总量**不得超过 5 个字节**；除这 5 个字节外，其余所有字节必须与原始附件完全一致。

**easy_rw_revenge**
> 攻击描述：上次行动中，你用时四小时成功的拿下了某个组织站点，为组织立下大功，该站点已经修复了漏洞，听说你是 PWN 高手，今天上午四小时请你再次拿下他（flag 在 `/flag`）
> 防御描述：你发现自己的单位也用了这个开源的站点，同时也存在这个漏洞，你需要给你的程序打补丁，你的领导要求你只能修复漏洞，不能破坏原有的鉴权逻辑，否则会导致功能异常。（一共有两个程序，proxy 程序和 pwn 程序，修补的时候**只需要更新 pwn 程序**即可）

**UpNodeTrap**
> A lightweight Node-based service has been deployed to handle file uploads.
> The developer claims the system is "safe and sandboxed".
> However, strange crashes have been reported under specific inputs.
> Can you discover a way to seize control?

**catchme**
> catchme if you can

## 已整理题解索引

| 题名 | 目录 | 关键手法 |
|---|---|---|
| easy_time | `题目\easy_time\` | Cookie `visited=yes` + 任意 `user` 绕过登录；`safe_extract_zip` 三防御全项目未调用 → `safe_upload` ZipSlip 写入 `/var/www/html/shell.php`；`fetch_remote_avatar_info` 未调 `_host_is_public` → SSRF 全量回显 |
| wso2 | `题目\wso2\` | SOAP 管理接口 `NDataSourceAdminService.testDataSourceConnection` → `RDBMSDataSourceReader` 只拦 `;init=` → H2 文件读写绕 validationQuery 长度限制 |
| IntraBadge | `题目\IntraBadge\` | `Cookie: user=admin`（`safe_key` 只做正则规范化）→ `/avatar` 存 `redis://` → Redis SSRF；`/preview` 传闭包函数进模板上下文 + `|safe` → Jinja2 `do_attr` CVE-2025-27516 逃逸 |
| MediaDrive | `题目\MediaDrive\` | `preview.php` 反序列化控 `basePath`/`encoding` → `iconv //IGNORE` 在 WAF 之后执行（TOCTOU 绕 `flag`）+ CVE-2024-2961 `ISO-2022-CN-EXT` 输出向无边界检查堆溢出 |
| minidb | `题目\minidb\` | 事务分支 `free(old_ptr)` 不走 `dec_ref` + `tx_start` 不 memset → 对 freed tcache chunk 的稳定写；两条路线：先知篇 house of cat / Alexander17 任意分配 + fake FILE |
| easy_rw_revenge | `题目\easy_rw_revenge\` | `add:-1` 使 `malloc` 失败但旧指针不清 → UAF；鉴权 `sub_1D86` 的 md5 `strcmp` 遇 `\x00` 提前结束（用户名 `aaabUYkl` / `OnkI` 两种命中）；先知篇 largebin→house of cat，Alexander17 走 tcache→栈 + `sendfile` ORW |
| UpNodeTrap | `题目\UpNodeTrap\` | `pwn` 就是 Node v25.8.0（`./pwn -p 'process.version'`）；`/upload` 的 `path.join(uploadsDir, filename)` 无校验 → `../index.html` 任意写；首页每请求重读盘 |
| catchme | `题目\catchme\` | UAF，`inspect`/`engrave` 只落 `ptr+8`；先知篇 house of storm（需堆地址 `0x56` 开头），Alexander17 走 unsorted+largebin 打 `__free_hook` |

## 公众号 / 博客线索

| 来源 | 标题 | 链接 | 覆盖 |
|---|---|---|---|
| 先知社区 · frank1q22 | 长城杯半决赛三道 Web —— 从 redis SSRF、ZipSlip 到 glibc iconv 溢出 | <https://xz.aliyun.com/news/91812> | IntraBadge / easy_time / MediaDrive（三题完整 + 审计方法论） |
| 先知社区 · follycat | 第三届长城杯半决赛-wso2：SOAP 管理接口 + H2 文件读写绕过 waf | <https://xz.aliyun.com/news/91852> | wso2 |
| 先知社区 · BR | CISCN&长城杯 2026 分区赛区 AWDP-Web | <https://xz.aliyun.com/news/91823> | MediaDrive（iconv 绕 WAF 简版） |
| 先知社区 · hellor | 2026 CISCN&长城杯半决赛 AWDP-PWN | <https://xz.aliyun.com/news/91900> | catchme / broken_message / easy_rw_revenge / minidb（四题完整，附件网盘 <https://pan.quark.cn/s/ed26974c74d5>） |
| 先知社区 · endowment | ciscn 及长城杯半决赛回顾 | <https://xz.aliyun.com/news/91820> | AWDP 防御视角（MediaDrive / easy_time 的 fix + supervisor 不重启的坑） |
| 博客园 · Alexander17 | CISCN&长城杯 半决赛 awdp pwn-all-break | <https://www.cnblogs.com/alexander17/p/19761028> | UpNodeTrap / easy_rw_revenge / broken_manager / minidb / catchme（五题完整，含反编译地址与常量） |
| 博客园 · seyedog | 2026 CISCNx长城杯半决赛复盘 | <https://www.cnblogs.com/seyedog/p/19814241> | UpNodeTrap（路径穿越 + 现场修法） |
| 博客 · chaomixian | 第三届长城杯半决赛（浙江） | <https://blog.chaomixian.top/posts/2026-ciscn-ccb-semi> | easy_time（ZipSlip payload 原文） |

未检索到微信公众号侧针对本场半决赛的完整题解。

## 命名与别名对照（重要）

同一道题在不同来源里名字不同，检索时两种都要试：

| 官方/附件名 | 别称 | 出处 |
|---|---|---|
| `broken_manager.zip` | `broken_message` | 先知 91900 用 `broken_message`；附件名与 Alexander17 用 `broken_manager`。本题目录取 `broken_message\`（便于与先知篇对齐），`attachments\` 里放 `broken_manager.zip` |

## 附件获取状态（逐项实测）

| 附件 | 大小 | 状态 |
|---|---|---|
| `broken_manager.zip` | 1,078,025 B | ✔ 已落 `题目\broken_message\attachments\` |
| `catchme.zip` | 861,972 B | ✔ 已落 `题目\catchme\attachments\` |
| `easy_rw_revenge.zip` | 1,078,870 B | ✔ 已落 `题目\easy_rw_revenge\attachments\` |
| `easy_time.zip` | 38,320 B | ✔ 已落 `题目\easy_time\attachments\` |
| `IntraBadge.zip` | 7,125 B | ✔ 已落 `题目\IntraBadge\attachments\` |
| `MediaDrive.zip` | 8,909 B | ✔ 已落 `题目\MediaDrive\attachments\` |
| `minidb.zip` | 926,240 B | ✔ 已落 `题目\minidb\attachments\` |
| `UpNodeTrap.zip` | 43,048,255 B | ✔ 已落 `题目\UpNodeTrap\attachments\` |
| `update_demo.zip` | 2,548 B | ✔ 已落 `题目\_update_demo\attachments\`（**打补丁流程演示包，非赛题**） |
| `wso2.zip` | — | ✘ 多次下载均为 0 字节；其内层是两层加密压缩（密码见题面），体积较大，GitHub 直连不稳定，**未获取** |

合计已落盘：**46,148,074 B ≈ 44.0 MB**，9/10 个附件。

下载基址：`https://github.com/CTF-Archives/2025-CCB-CISCN-Semis/releases/download/attachments/<文件名>`

## 未获取清单

1. **`wso2.zip`**：唯一缺失的官方附件。0 字节（下载中断），需重试；内层两层加密压缩，第一层密码 `Huidanglingjueding,yilanzhongshanxiao.202603.` 重复两遍，第二层 `31abbb0409f31a1d9369d89f70e32594`。
2. **wso2 的完整 exp / payload**：`wso2_WP.md` 原理链完整（漏洞链、sink 位置、被拦的 `;init=` 字符串、H2 文件读写方向），但**没有可直接运行的 payload**，公开题解也只到方法层。
3. **MediaDrive 的 `cnext-exploit` 实战参数**：CVE-2024-2961 的原理、溢出字节、Zend MM `free_slot` 布局、`php://filter` 原语链都已记录，但作者未贴本题的具体堆风水偏移，未复制工具参数。
4. **easy_time 的 flag 与 admin 密码用途**：`app.db` 里 admin 的 `avatar_url` 预置 `http://127.0.0.1:8888`，而 `supervisord` 只起 80 与 5000，**8888 无服务定义** —— 该预置值的用途未解明。
5. **各题 flag 字面值**：八题中仅 UpNodeTrap 的公开题解给了 flag 出口分析，其余各题作者均未贴 flag 字面值，本整理一律不臆造。
6. **官方积分榜与晋级名单**：AWDP 赛制下各赛区排名未公开，仅有「各赛区前 25 名共 150 队晋级决赛」的官方口径。

## 参考

- 官方仓库 <https://github.com/CTF-Archives/2025-CCB-CISCN-Semis>
- 半决赛赛区与晋级信息：中国青年网 2026-03-23、科技日报、光明网报道
- 赛事官网 <https://ccb.itsec.gov.cn/>
- 决赛（2026-04-28 福州）见 `..\决赛\README.md`
