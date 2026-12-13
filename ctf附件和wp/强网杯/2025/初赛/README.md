---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
官方原称: 线上赛（Quals）
时间: 2025-10-18 起（线上赛）
抓取时间: 2026-12-13
---

# 第九届强网杯 · 初赛（线上赛）题解汇总

- 官方赛事：第九届「强网杯」全国网络安全挑战赛，线上赛阶段。
- 官方题面与附件来源：`CTF-Archives/2025-qwbs9-quals`（Release tag `attachments`，2025-12-02）。
- 本题库共 **38 题**：Misc 10、Crypto 5、Reverse 5、Pwn 10、Web 8（另有 2 题计入 Misc/Web，见下表方向列）。

## 一、题目总表

完整度定义：`完整` = 有可复现的分析 + 脚本/关键数据；`摘要` = 有部分真实细节但不足以整体复现；`仅题目描述` = 未检索到公开题解，只保留官方题面。

| 方向 | 题名 | 完整度 | 附件数 | 附件大小(字节) | 主要来源 |
|---|---|---|---|---|---|
| Misc | 签到 | 完整 | 0 | 0 | W&M / Polaris |
| Misc | 问卷调查 | 完整 | 0 | 0 | Ginkgo / W&M |
| Misc | 谍影重重6.0 | 完整 | 1 | 25,350,558 | jiegec / metaviii / Ginkgo / W&M |
| Misc | Personal Vault | 摘要 | 0 | 0 | W&M / SAINTSEC |
| Misc | Secured Personal Vault | 仅题目描述 | 0 | 0 | — |
| Misc | BlackPearl | 摘要 | 0 | 0 | metaviii |
| Misc | The_Interrogation_Room | 完整 | 1 | 2,506 | Ginkgo |
| Misc | Qcalc | 摘要 | 1 | 5,525,442 | W&M |
| Misc | legacyOLED | 完整 | 1 | 10,237 | jiegec / W&M |
| Misc | cpc | 完整 | 0 | 0 | W&M |
| Crypto | Blurred | 完整 | 1 | 751 | W&M / Lst4r / DexterJie |
| Crypto | check-little | 完整 | 1 | 1,629 | jiegec / W&M / Ginkgo / Polaris / SAINTSEC / Lst4r / iyheart |
| Crypto | ezran | 完整 | 1 | 7,201 | W&M / Ginkgo / iyheart / Lst4r |
| Crypto | sk | 完整 | 1 | 1,186 | W&M / Lst4r / DexterJie |
| Crypto | theorezhnp | 仅题目描述 | 1 | 1,249 | — |
| Reverse | tradre | 完整 | 1 | 10,678 | xia0ji233 / Ginkgo / k0ct / Polaris / W&M |
| Reverse | butterfly | 完整 | 1 | 260,570 | jiegec / W&M / Ginkgo / SAINTSEC（+本机实测） |
| Reverse | PolyEncryption | 摘要 | 1 | 26,248 | watermelonabc |
| Reverse | ABabyChal | 仅题目描述 | 1 | 13,315,515 | — |
| Reverse | iked | 仅题目描述 | 1 | 1,899,661 | — |
| Pwn | adventure | 完整 | 1 | 1,011,836 | Polaris / SAINTSEC / W&M |
| Pwn | flag-market | 完整 | 1 | 4,310 | iyheart / SAINTSEC / Ginkgo / Polaris / W&M |
| Pwn | bph | 完整 | 1 | 3,823 | SAINTSEC / Ginkgo / 先知 xz.aliyun.com / Polaris / W&M |
| Pwn | sockserver | 摘要 | 1 | 11,812 | W&M / Polaris |
| Pwn | babyjs | 摘要 | 1 | 2,025,201 | NázrinKacsa |
| Pwn | babybus | 仅题目描述 | 1 | 4,706,764 | — |
| Pwn | go2php | 仅题目描述 | 1 | 762,538 | — |
| Pwn | tradpwn | 仅题目描述 | 1 | 1,003,755 | — |
| Pwn | file-system | 完整 | 1 | 5,923 | a1b2rt |
| Pwn | ez-stack | 仅题目描述 | 1 | 1,039,720 | — |
| Web | SecretVault | 完整 | 1 | 63,299 | lamentxu / sakura / Ginkgo / W&M / Polaris |
| Web | ezphp | 完整 | 0 | 0 | sakura / lamentxu / W&M / Polaris |
| Web | bbjv | 完整 | 1 | 18,286,106 | sakura / Ginkgo / W&M / Polaris / SAINTSEC |
| Web | yamcs | 完整 | 1 | 699 | sakura / Ginkgo / W&M / Polaris / SAINTSEC |
| Web | CeleRace | 完整 | 1 | 44,730 | sakura |
| Web | PTer | 完整 | 1 | 7,046,851 | sakura / SAINTSEC |
| Web | 日志系统 | 摘要 | 1 | 2,046 | W&M |
| Web | anime | 仅题目描述 | 0 | 0 | — |

小计：**完整 22 题 / 摘要 7 题 / 仅题目描述 9 题**，合计 **38 题**。
附件：**30 个题目目录带附件**，合计 **82,432,844 字节（约 78.6 MB）**（每题目录内保留官方原始压缩包，文件名带官方 md5）。
无附件的题（纯远程靶场或网盘发放）：签到、问卷调查、Personal Vault、Secured Personal Vault、BlackPearl、cpc、ezphp、anime。

## 二、来源清单

### 2.1 官方 / 题面
- 官方题面与附件：`https://github.com/CTF-Archives/2025-qwbs9-quals`（Release `attachments`）
- 官网：`https://www.qiangwangbei.com/`

### 2.2 战队 / 个人 WP（均已抓取正文）
| 来源 | 覆盖题目 |
|---|---|
| W&M 战队博客《强网杯2025 By W&M》 https://blog.wm-team.cn/index.php/archives/87/ | SecretVault、ezphp、bbjv、Yamcs、日志系统、flag-market、sockserver、Bph、tradre、Buttferfly、谍影重重6.0、Personal Vault、The_Interrogation_Room、Qcalc、cpc、legacyOLED、Blurred、check-little、sk、ezran |
| Polaris《强网杯S9-Polaris战队Writeup》 https://blog.xmcve.com/2025/10/20/强网杯S9-Polaris战队Writeup/ | adventure、flag-market、sockserver、bph、ez-stack、tradre、butterfly、SecretVault、ezphp、bbjv、yamcs、check-little、签到、谍影重重6.0 |
| Ginkgo《2025强网杯 write up》 https://cn-sec.com/archives/4597026.html | SecretVault、bbjv、yamcs、问卷调查、The_Interrogation_Room、谍影重重6.0、Personal Vault、签到、check-little、ezran、flag-market、bph、butterfly、tradre |
| SAINTSEC《第九届强网杯初赛WriteUp》 https://cn-sec.com/archives/4597169.html | PTer、yamcs、bbjv、flag-market、adventure、Bph、check-little、Personal Vault、butterfly |
| jiegec（Redbud，2492 分第 9） https://github.com/jiegec/ctf-writeups/tree/master/docs/2025-10-18-qiangwangbei-quals-2025 | check-little、legacyOLED、谍影重重6.0、butterfly |
| sakuraraindrop《强网杯S9-web》 https://sakuraraindrop.github.io/2025/11/04/强网杯S9-web | bbjv、yamcs、SecretVault、ezphp、PTer、日志系统、anime、CeleRace |
| LAMENTXU《2025 强网杯》 https://www.cnblogs.com/LAMENTXU/articles/19156437 | SecretVault、ezphp |
| NázrinKacsa《[2025 强网杯] Pwn writeup》 | babyjs、flag-market |
| iyheart《2025-强网杯S9-wp》 https://iyheart.github.io/2025/11/26/CTFblog/ | flag-market、ez-stack、check-little、ezran |
| DexterJie《2025强网杯》 https://dexterjie.github.io/2025/10/20/2025强网杯/ | check-little、ezran、sk、Blurred |
| Lst4r《强网杯 2025 wp》 https://lst4r-max.github.io/2025/11/08/强网杯 2025 wp/ | check-little、ezran、sk、Blurred |
| Watermelonabc《2025 强网杯S9 Reverse 复现》 | PolyEncryption |
| metaviii《强网杯2025 misc 题解》 https://metaviii.github.io/2025/10/强网杯2025misc题解 | 谍影重重6.0、BlackPearl |
| a1b2rt《qwb-s9-file-system》 https://a1b2rt.cn/archives/qwb-s9-file-system | file-system |
| 1k0ct《强网杯S9-tradre-Writeup》 https://1k0ct.github.io/2025/11/12/强网杯S9-tradre-Writeup | tradre |
| xia0ji233《强网杯S9初赛Reverse writeup》 https://xia0ji233.pro/2025/10/20/qwb2025_pre_reverse/ | tradre |
| 先知社区《2025 强网杯S9 pwn - bph 复盘详解》 https://xz.aliyun.com/news/19258 | bph（任意地址写 00 → RCE 新技巧） |

### 2.3 微信公众号线索（正文未能完整抓取，仅记录标题/链接/公众号）
| 公众号 | 标题 | 链接 | 说明 |
|---|---|---|---|
| SAINTSEC | 第九届强网杯初赛WriteUp | https://cn-sec.com/archives/4597169.html | 已通过 cn-sec 转载取得全文 |
| Ginkgo信息安全实验室 | 2025强网杯 write up By Ginkgo | https://cn-sec.com/archives/4597026.html | 已通过 cn-sec 转载取得全文 |
| 山警网络空间安全实验室 | 强网杯S9 线下赛 RealWorld TrustSQL & AWDU Pwn 题解 | http://mp.weixin.qq.com/s/6oVounsRmJKO3B6maH4drA | 决赛题解，见决赛 README |
| 赛查查 | 强网杯2025决赛复现 | https://cn-sec.com/archives/4797364.html | 决赛题解，见决赛 README |
| （强网杯官方） | 第九届强网杯收官报道 | https://mp.weixin.qq.com/s/R5mfAAhwjO1-IvELqP-AKg | 赛程/榜单核对 |
| 未知（sakura 文中引用） | 日志系统 / anime 相关 | https://mp.weixin.qq.com/s/oHrFdG0vvHKNlWguUWVXAA | 正文未抓到，题解未获取 |

### 2.4 赛事信息核对
- 第九届线下赛 2025-11 收官，共 32 队，首次采用 Real World（RW）+ Attack With Defence Ultra（AWDU）混合赛制。
- 初赛分值榜前五（nese.team/awards/2025 转载官方）：babybus(pwn) 412 · ez-stack(pwn) 385 · babyjs(pwn) 374 · sockserver(pwn) 348 · blurred(crypto) 334。
- 参考：`https://www.secrss.com/articles/85298`、`https://nese.team/awards/2025`。

## 三、未获取清单

以下 9 题**公开题解未检索到**，仅保留官方题面（`完整度: 仅题目描述`）：

1. **Secured Personal Vault**（Misc）— 官方仅给百度网盘链接 `1Lo45kFwSwrXzm52GEv5zdw`（提取码 GAME），无题解。
2. **theorezhnp**（Crypto）— nc 靶场 `47.105.112.224 11421`，未检索到公开 WP。
3. **ABabyChal**（Reverse）— 附件含 `libark_jsruntime.so` 41 MB，无公开 WP。
4. **iked**（Reverse）— 附件含 VPN 流量 pcap，无公开 WP。
5. **babybus**（Pwn）— QEMU 内核方向，无公开 WP。
6. **go2php**（Pwn）— 无公开 WP。
7. **tradpwn**（Pwn）— 无公开 WP。
8. **ez-stack**（Pwn）— iyheart/Polaris 文中该题章节为空标题，无实质内容。
9. **anime**（Web）— 靶场 `47.105.120.74:1001`，sakura 文只给公众号链接，正文未获取。

以下 7 题为**摘要**（有部分真实细节但不足以整体复现）：

- **Personal Vault**（Misc）：W&M 给出 windbg 线索（`personalVaultKernel.sys`、mailslot `\mailslot_e60a23e2`）与非预期解（FileLocator Pro 搜 UTF-16 flag）；SAINTSEC 只有一句「直接搜 flag{」。
- **BlackPearl**（Misc）：metaviii 给出完整链路（PCM → 频谱图 → 摩斯 → base32 → rar 掩码爆破）但无脚本。
- **Qcalc**（Misc）：W&M 给出完整漏洞链（deeplink → BridgeActivity → SnakeYAML 反序列化 → PingUtil 命令执行）但只有截图无脚本。
- **PolyEncryption**（Reverse）：watermelonabc 给出 ILSpy 反编译与 DIE 提取 python 端的方法，未给最终 flag。
- **sockserver**（Pwn）：W&M/Polaris 给出 ret2dl 伪造 link_map 思路，无完整 exp。
- **babyjs**（Pwn）：NázrinKacsa 给出完整漏洞分析（`js_array_buffer_transfer` 未同步 TypedArray 视图）与利用思路，exp 只给了开头片段。
- **日志系统**（Web）：W&M 给出完整链（正则缺陷写 `/upload/2025101.php` → jboss-4.2.3 remoting 打内网），无脚本。

## 四、目录约定

```
初赛/
├── README.md                 # 本文件
├── 题目/
│   └── <题名>/
│       ├── <题名>_题目.md      # 官方题面原文（引用块 / Hint / 网盘链接与提取码）
│       ├── <题名>_WP.md        # YAML 头 + 题面 → 分析 → 步骤 → 脚本 → flag
│       ├── <脚本>.py/.c/.sage  # 可复现脚本（仅在有真实来源时提供）
│       └── attachments/        # 官方原始附件（文件名带官方 md5）
└── 附件汇总/                   # 公共/全量附件（Release 全量包）
```

## 五、备注

- 所有 flag 均来自公开 WP 原文或本机对附件的实测复现，未做任何推测填充。
- `butterfly` 的 flag 经本机对 `encode.dat` 实测确认为 `flag{butter_fly_mmx_encode_7778167}`（Polaris 文中的 `777819` 与附件数据不符）。
- 附件未做二次打包，保留官方原始压缩包；解包方式见各题目录内 WP 的说明。
