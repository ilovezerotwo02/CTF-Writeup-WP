# 长城杯 2025（第三届）· 初赛

> **赛制**：第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届「长城杯」网数智安全大赛（防护赛）**初赛**。
> **线上赛时间**：2025-12-28。本目录按**赛季**归档（第三届赛季 = 2025-12 初赛 → 2026-03-22 半决赛 → 2026-04-28 福州总决赛）。
> **抓取时间**：2026-12-13。

---

## 一、目录结构

```
长城杯/2025/初赛/
├── README.md                      # 本文件
└── 题目/
    └── <题名>/
        ├── <题名>_题目.md          # 官方题面（YAML 头 + 原文引用）
        ├── <题名>_WP.md            # 题解（YAML 头 + 分析/步骤/Flag/参考）
        └── attachments/            # 附件（本题无附件时为空目录）
```

**共 32 题**，六个方向：Web安全 11 / PWN 6 / 流量分析 6 / 逆向工程 4 / 密码学 3 / AI安全 2。

## 二、完整度统计

| 完整度 | 数量 | 含义 |
|---|---|---|
| 完整 | 17 | 有真实公开题解，含分析、步骤、flag 或可复现结论 |
| 摘要 | 3 | 有公开题解但只覆盖部分环节（如只给思路/只给前半段） |
| 仅题目描述 | 12 | 官方题面齐全，公开渠道零题解；正文明确标注「公开题解未检索到」 |

合计 32 题。**附件 17/17 已获取**（另有 10 题为纯远程环境，赛方无附件；5 题 `SnakeBackdoor-2~6` 共用同一合并包）——见第五节。

## 三、题目总表

| 方向 | 题名 | 解出数 | WP 完整度 | 附件 | 题面要点 |
|---|---|---|---|---|---|
| AI安全 | 欺诈猎手的后门陷阱 | 133 | 仅题目描述 | `AI安全-欺诈猎手的后门陷阱.zip` | XGBoost 欺诈检测模型（.pth 封装）黑箱测试逆向定位后门触发规则，构造高风险样本使模型错误批准，解密响应中的 FLAG |
| AI安全 | The Silent Heist | 778 | 完整 | `AI安全-The_Silent_Heist.zip` | Isolation Forest 反欺诈系统 20 维统计特征，用 public_ledger.csv 1000 条正常交易逆推分布并伪造新记录 |
| PWN | robo | 1 | 仅题目描述 | `PWN-robo.zip` | 「真的有点粗心呢～」 |
| PWN | easy_rw | 37 | 仅题目描述 | `PWN-easy_rw.zip` | 直播平台站点拿下（远程环境） |
| PWN | ram_snoop | 77 | 完整 | `PWN-ram_snoop.zip` | 「That's where the flag is hidden.」 |
| PWN | minihttpd | 47 | 仅题目描述 | `PWN-minihttpd.zip` | 嵌入式 C 语言 httpd 框架安全测试 |
| PWN | smart_home | 1 | 仅题目描述 | `PWN-smart_home.zip` | SmartHome Hub 固件逆向，flag 位于 /flag（远程环境） |
| PWN | RediShell | 1 | 仅题目描述 | 无附件（远程环境） | 未授权 Redis 实例 + 同版本二进制，内部映射端口 9999 |
| Web安全 | JavaSql | 0 | 仅题目描述 | `Web安全-JavaSql.zip` | 「SQL注入但是Java」 |
| Web安全 | 0o0o0o0o0 | 4 | 摘要 | 无附件（远程环境） | 排查 users 与 datas 的风险（远程 http 环境） |
| Web安全 | AI_WAF | 869 | 摘要 | 无附件（远程环境） | 绕过 AI WAF 获取 NexaData 秘密（远程 http 环境） |
| Web安全 | complexweb | 3 | 仅题目描述 | 无附件（远程环境） | 无描述，仅远程 http 环境（远程环境） |
| Web安全 | Deprecated | 123 | 摘要 | `Web安全-Deprecated.zip` | 「无描述」 |
| Web安全 | Easy_search | 1 | 仅题目描述 | 无附件（远程环境） | 查询触发 403，找 403 后面的问题（远程环境） |
| Web安全 | EzJava | 385 | 完整 | 无附件（远程环境） | 公告管理系统已清除常用系统命令，读取根目录敏感文件（远程环境） |
| Web安全 | hellogate | 1187 | 完整 | 无附件（远程环境） | 「无描述」 |
| Web安全 | hjppx | 10 | 仅题目描述 | 无附件（远程环境） | 服务器上下载的一堆奇怪东西，排查该功能是否存在问题（远程环境） |
| Web安全 | redjs | 720 | 完整 | 无附件（远程环境） | 部署了常用框架，看是否有问题（远程环境） |
| Web安全 | dedecms | 643 | 完整 | 无附件（远程环境） | 「无描述」 |
| 密码学 | ECDSA | 1497 | 完整 | `密码学-ECDSA.zip` | 「ECDSA一定是安全的吗？提交格式：flag{私钥的MD5值}」 |
| 密码学 | EzFlag | 1104 | 完整 | `密码学-EzFlag.zip` | 「这是一个简单的逆向，轻轻松松获取flag」 |
| 密码学 | RSA_NestingDoll | 813 | 完整 | `密码学-RSA_NestingDoll.zip` | 「无描述」 |
| 流量分析 | SnakeBackdoor-1 | 1435 | 完整 | `流量分析-SnakeBackdoor.zip（6 题共用）` | 爆破成功的后台密码 flag{xxxxxxxxx} |
| 流量分析 | SnakeBackdoor-2 | 1314 | 完整 | 共用包（见 -1） | Flask 应用 SECRET_KEY |
| 流量分析 | SnakeBackdoor-3 | 953 | 完整 | 共用包（见 -1） | 木马通信加密算法的密钥字符串 |
| 流量分析 | SnakeBackdoor-4 | 847 | 完整 | 共用包（见 -1） | 二进制后门进程执行的本体文件名（仅文件名） |
| 流量分析 | SnakeBackdoor-5 | 509 | 完整 | 共用包（见 -1） | 逆向木马样本，提取通信加密密钥（hex 小写） |
| 流量分析 | SnakeBackdoor-6 | 148 | 完整 | 共用包（见 -1） | 攻击者获取服务器中的 flag |
| 逆向工程 | Eternum | 287 | 仅题目描述 | `逆向工程-Eternum.zip` | Eternal control, eternal resistance. |
| 逆向工程 | babygame | 858 | 完整 | `逆向工程-babygame.zip` | 收集所有金币后才能验证隐藏 Flag |
| 逆向工程 | wasm-login | 894 | 完整 | `逆向工程-wasm-login.zip` | 找回成功登录时的时间戳，提交 32 位小写 hex check 值 |
| 逆向工程 | vvvmmm | 159 | 仅题目描述 | `逆向工程-vvvmmm.zip` | Arise now, ye Tarnished!（上古巨龙） |

> 解出数为官方 README 公布值。`JavaSql | 0` 表示全场零解出。

## 四、官方题面来源

基准题面：`https://github.com/CTF-Archives/2025-CCB-CISCN-Quals` 的 `README.md`（格式 `### 题名 | 解出数` + `>` 引用题面），本地副本在 `..\_repos\2025-CCB-CISCN-Quals\README.md`。

题解来源（全部真实抓取并转 Markdown，按首次出现的队伍/站点排列）：

| 来源 | 站点 | URL | 覆盖题目 |
|---|---|---|---|
| 落樱（luoy.ing） | 个人博客 | <https://luoy.ing/posts/ciscn-s19-quals-writeup/> | ECDSA、EzFlag、babygame、hellogate、redjs、wasm-login |
| 墨凌（blog.moling.ink） | 个人博客 | <https://blog.moling.ink/articles/2025-ccb-ciscn/> | ECDSA、EzFlag、The Silent Heist、hellogate |
| c1oudfL0w0 | GitHub Pages | <https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/> | 0o0o0o0o0、AI_WAF、Deprecated、EzJava、dedecms、hellogate、redjs |
| chuzoux.top | 个人博客 | <https://chuzoux.top/posts/2025-ccb-ciscn-quals/> | SnakeBackdoor-1~4、redjs |
| Havoc | 博客园 | <https://www.cnblogs.com/Havoc/articles/19422254> | SnakeBackdoor-1~4、babygame、dedecms、wasm-login |
| VMw@r3（sunnyhmz.top） | 个人博客 | <https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup> | The Silent Heist、RSA_NestingDoll、SnakeBackdoor-1~4 |
| aristore.top | 个人博客 | <https://aristore.top/posts/CISCN2025Quals/> | SnakeBackdoor-5、SnakeBackdoor-6、The Silent Heist |
| moyuin.top | 个人博客 | <https://moyuin.top/blog/> | ECDSA、EzFlag、RSA_NestingDoll、Deprecated、ram_snoop、wasm-login |

## 五、附件（已全部获取）

官方把全部附件打成一个 `attachments.zip`（Release tag `attachments`）。

**核实记录**：官方 release 元数据 `size` = **81,641,704 B**，`sha256` = `ca3574d806e7c9f4ef6f38643a86de94abea3227172bbf35fba1110a36ebdf68`，`download_count` = 1931，`published` = 2025-12-28T12:21:42Z。

**实际获取路径（记录踩坑，供复现）**：

1. 直连 `https://github.com/CTF-Archives/2025-CCB-CISCN-Quals/releases/download/attachments/attachments.zip` 多次下载，落地文件为 81,658,088 B / 82,070,131 B 等，**比官方 size 多出 16,384 B 及以上垃圾尾**。`zipfile.ZipFile` 报 `BadZipFile: File is not a zip file`；`Expand-Archive` 报「找不到中央目录结尾记录」。
2. 手工解析该文件：EOCD 记录位于 offset `81641682`，`cdsize=2157`、`cdoff=81639525`、`17 entries`，且 `cdoff + cdsize == 81641682` 自洽 —— 说明**真身长度就是 81,641,704 B**，多出来的都是传输层追加的垃圾。
3. 按官方 size 精确截断（`python` 读到 `81641704` 字节写出 `att_fixed.zip`），`ZipFile` 即可正常打开。**截断这一步是有效的**（早期一版 README 写成「截断也无效」是错的，已更正）。
4. 截断后 `testzip()` 仅剩 2 个坏 entry：`PWN-ram_snoop.zip`（`zlib.error: Error -3 while decompressing data: invalid stored block lengths`）与 `逆向工程-babygame.zip`（`BadZipFile: Bad CRC-32`）—— 损坏位于源包自身的数据区，不是截断造成的。其余 **15/17 entry 一次解压成功**。
5. 这 2 个 entry 改用 release CDN 直链（`release-assets.githubusercontent.com`，带 `se=` 签名，Range 请求可用）做 HTTP Range 分段下载单独补齐，落地后 `zipfile.testzip()` 均返回 `None`。
6. 最终 17 个 entry 全部可解压、CRC 全对，`_tools\verify_att.py` 复核：**22 个文件、17 个 zip、`testzip()` 全 None**。

17 个 entry 的分发结果（各题目 `attachments\` 下的原文件名）：

| entry | 字节 | → 题目 |
|---|---|---|
| `AI安全-The_Silent_Heist.zip` | 178,155 | The Silent Heist |
| `AI安全-欺诈猎手的后门陷阱.zip` | 114,517 | 欺诈猎手的后门陷阱 |
| `PWN-easy_rw.zip` | 851,358 | easy_rw |
| `PWN-minihttpd.zip` | 844,389 | minihttpd |
| `PWN-ram_snoop.zip` | 14,310,154 | ram_snoop |
| `PWN-robo.zip` | 2,650,882 | robo |
| `PWN-smart_home.zip` | 3,519 | smart_home |
| `Web安全-Deprecated.zip` | 77,349 | Deprecated |
| `Web安全-JavaSql.zip` | 19,971,470 | JavaSql |
| `密码学-ECDSA.zip` | 10,713 | ECDSA |
| `密码学-EzFlag.zip` | 5,589 | EzFlag |
| `密码学-RSA_NestingDoll.zip` | 2,083 | RSA_NestingDoll |
| `流量分析-SnakeBackdoor.zip` | 4,058,948 | SnakeBackdoor-1（2~6 存 `附件位置.txt` 指路，全 tree 只留一份） |
| `逆向工程-babygame.zip` | 35,052,232 | babygame |
| `逆向工程-Eternum.zip` | 2,408,247 | Eternum |
| `逆向工程-vvvmmm.zip` | 1,092,261 | vvvmmm |
| `逆向工程-wasm-login.zip` | 143,831 | wasm-login |

**17/17 全部落盘**，`attachments\` 下实际占用 **81,776,562 B = 77.99 MB**（含 5 份 173 B 的 `附件位置.txt` 指路文件）。校验脚本：`..\_tools\verify_att.py`。

**zip 内没有、纯远程环境的 10 题**（无附件属正常）：`0o0o0o0o0`、`AI_WAF`、`complexweb`、`Easy_search`、`EzJava`、`hellogate`、`hjppx`、`redjs`、`dedecms`、`RediShell`。题面本身写明「本题下发后，请通过 http 访问相应的 ip 和 port」，赛方不下发程序。

## 六、未获取清单（12 题零公开题解）

| 题名 | 方向 | 解出数 | 检索情况 |
|---|---|---|---|
| 欺诈猎手的后门陷阱 | AI安全 | 133 | 多引擎（Bing / Baidu / sogou / wechat / anysearch）与 GitHub 检索均无题解，模型后门题无人公开 |
| robo | PWN | 1 | 仅 1 队解出，无公开 WP |
| easy_rw | PWN | 37 | 无公开 WP |
| minihttpd | PWN | 47 | 无公开 WP |
| smart_home | PWN | 1 | 仅 1 队解出，无公开 WP |
| RediShell | PWN | 1 | 仅 1 队解出，无公开 WP |
| JavaSql | Web安全 | 0 | 全场零解出，无 WP |
| complexweb | Web安全 | 3 | 无公开 WP |
| Easy_search | Web安全 | 1 | 仅 1 队解出，无公开 WP |
| hjppx | Web安全 | 10 | 无公开 WP |
| Eternum | 逆向工程 | 287 | 287 队解出但无公开 WP |
| vvvmmm | 逆向工程 | 159 | 无公开 WP |

## 七、公众号线索

通过 `wechat` / `sogou` 引擎检索公众号文章，命中情况：

| 公众号/标题 | 状态 |
|---|---|
| 「第三届长城杯初赛 WriteUp」类文章 | 多数指向 cnblogs / 个人博客同一批作者（Havoc、c1oudfL0w0），无新增题解 |
| 「NKPlayers」公众号《2026 长城杯半决赛 wp》 | 已抓（半决赛用，非初赛），见 `..\半决赛\README.md` |

## 八、检索记录

试过的、确认无结果的路径：

- `https://github.com/CTF-Archives/2025-qwbs9`、`2025-CCB`、`2025-CCB-CISCN`：404（正确仓库名只有 `2025-CCB-CISCN-Quals` / `2025-CCB-CISCN-Semis` / `2025-ccb-final`）。
- `https://api.github.com/*`：本机 IP 被限流 403，`/releases` 只能靠 `curl` 抓 `releases/expanded_assets/<tag>` 页面解析。
- 官方比赛站 `ccb.itsec.gov.cn`：只发布公告与获奖名单，不发布题目与 WP。

## 九、与相邻阶段的关系

| 阶段 | 时间 | 目录 |
|---|---|---|
| 初赛 | 2025-12-28 | 本目录 |
| 半决赛 | 2026-03-22 | `..\半决赛\` （AWDP + ISW，8 题，附件 9/10） |
| 总决赛 | 2026-04-28 福州 | `..\决赛\` （15 项，附件 0/15） |
| 2024 赛季 | 2024-12 ~ 2025-04 | `..\..\2024\` （第二届，初赛 24 题 / 半决赛 / 决赛） |
