# 强网杯 2024（第八届）· 初赛（线上赛）题目整理

> 官方赛程名称：第八届「强网杯」全国网络安全挑战赛 **线上赛**（本目录按规范统一记为「初赛」）。
> 比赛时间：2024-11-02 起，赛程 32 小时。
> 整理范围：29 道公开题目（Misc 5 / Crypto 7 / Reverse 6 / Pwn 6 / Web 5），题面、附件、公开题解 WP 全部落地。

## 目录结构

```
初赛\
├─ README.md                  ← 本文件
├─ 题目\<题名>\
│   ├─ <题名>_题目.md          ← 官方题面（含 YAML 头，来源 CTF-Archives/2024-qwbs8）
│   ├─ <题名>_WP.md            ← 题解 WP（YAML 头 + 题面→分析→步骤→exp→flag）
│   └─ attachments\           ← 原样保存的官方附件
└─ 附件汇总\master_of_dfir.zip ← Master of DFIR 两题共用的整包（避免重复存放）
```

## 题目总表

分值/解出数：官方未公开本届线上赛的逐题动态积分与解出数，下表该列记「未公开」。

| 题名 | 方向 | 分值/解出数 | WP 完整度 | 附件 | 来源链接 |
|---|---|---|---|---|---|
| 21_steps | Crypto | 未公开 | 完整 | 1（0.00 MB） | [CTF-Archives](https://github.com/CTF-Archives/2024-qwbs8) / [x_dexter_q](https://dexterjie.github.io/2024/11/04/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF) / [or4nge](https://cn-sec.com/archives/3364589.html) |
| AbstractMaze | Misc | 未公开 | 摘要 | 2（0.07 MB） | [or4nge](https://cn-sec.com/archives/3364589.html) |
| ECRandom_game | Crypto | 未公开 | 完整 | 1（0.00 MB） | [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) |
| EasyRSA | Crypto | 未公开 | 完整 | 1（0.00 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [x_dexter_q](https://dexterjie.github.io/2024/11/04/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF) / [cnsec_3](https://cn-sec.com/archives/3354853.html) |
| EzCalc | Web | 未公开 | 完整 | 1（12.27 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [jaspersec](https://jaspersec.top/posts/357825894.html) |
| Master of DFIR - Coffee | Misc | 未公开 | 完整 | 共用整包（见附件汇总） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) / [or4nge](https://cn-sec.com/archives/3364589.html) |
| Master of DFIR - Phishing | Misc | 未公开 | 完整 | 共用整包（见附件汇总） | [官方 README（含 13 问答案）](https://github.com/CTF-Archives/2024-qwbs8) / [xmcve](https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup) |
| Playground | Web | 未公开 | 完整 | 1（70.45 MB） | [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) / [jaspersec](https://jaspersec.top/posts/357825894.html) |
| Proxy | Web | 未公开 | 完整 | 1（6.59 MB） | [cnsec_3](https://cn-sec.com/archives/3354853.html) / [jaspersec](https://jaspersec.top/posts/357825894.html) / [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) |
| Proxy_revenge | Web | 未公开 | 完整 | 1（6.58 MB） | [jaspersec](https://jaspersec.top/posts/357825894.html) / [yllhwa](https://blog.yllhwa.com/qwb-2024-proxy-revenge-wp/) |
| PyBlockly | Web | 未公开 | 完整 | 1（0.00 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [jaspersec](https://jaspersec.top/posts/357825894.html) / [Heihu Share 转载](https://cn-sec.com/archives/3352494.html) |
| apbq | Crypto | 未公开 | 完整 | 1（0.01 MB） | [x_dexter_q](https://dexterjie.github.io/2024/11/04/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF) / [or4nge](https://cn-sec.com/archives/3364589.html) / [cnsec_3](https://cn-sec.com/archives/3354853.html) |
| baby_heap | Pwn | 未公开 | 完整 | 1（0.91 MB） | [xz.aliyun 15636](https://xz.aliyun.com/news/15636) / [zjw1nd](https://zjw1nd.github.io/2024/11/10/How2Heap%E5%AE%9E%E6%88%98%E2%80%94%E2%80%94%E5%BC%BA%E7%BD%91%E6%9D%AF2024babyheap) / [cnsec_3](https://cn-sec.com/archives/3354853.html) |
| boxx | Reverse | 未公开 | 完整 | 1（0.01 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [or4nge](https://cn-sec.com/archives/3364589.html) / [fanshanng](https://fanshanng.cn/p/qwbs8) / [Aaron](https://aar0n3906.github.io/2024/11/28/%E5%BC%BA%E7%BD%91%E6%9D%AF2024%E9%83%A8%E5%88%86re) |
| chat_with_me | Pwn | 未公开 | 完整 | 1（0.36 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [xmcve](https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup) / [xz.aliyun 15636](https://xz.aliyun.com/news/15636) |
| electronic_game | Crypto | 未公开 | 完整 | 1（0.00 MB） | [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) |
| expect_number | Pwn | 未公开 | 完整 | 1（0.01 MB） | [xz.aliyun 15636](https://xz.aliyun.com/news/15636) / [W&M](https://blog.wm-team.cn/index.php/archives/85) / [xmcve](https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup) |
| ez_vm | Reverse | 未公开 | 摘要 | 1（0.31 MB） | [xmcve](https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup) |
| homomor_game | Crypto | 未公开 | 摘要 | 1（0.52 MB） | 公开题解未检索到 |
| mips | Reverse | 未公开 | 完整 | 1（2.64 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [cnsec_3](https://cn-sec.com/archives/3354853.html) / [fanshanng](https://fanshanng.cn/p/qwbs8) / [or4nge](https://cn-sec.com/archives/3364589.html) |
| old_fashion_apache | Pwn | 未公开 | 仅题目描述 | 1（9.96 MB） | 公开题解未检索到 |
| pickle_jail | Misc | 未公开 | 完整 | 1（0.00 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) |
| prpr | Pwn | 未公开 | 完整 | 1（0.01 MB） | [xmcve](https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup) |
| qroute | Pwn | 未公开 | 摘要 | 1（0.84 MB） | [xz.aliyun 15636](https://xz.aliyun.com/news/15636) |
| remem | Reverse | 未公开 | 完整 | 1（0.33 MB） | [S1uM4i](https://blog.s1um4i.com/2024-QWBCTF) |
| solve2-apk | Reverse | 未公开 | 完整 | 1（0.88 MB） | [Aaron](https://aar0n3906.github.io/2024/11/28/%E5%BC%BA%E7%BD%91%E6%9D%AF2024%E9%83%A8%E5%88%86re) |
| traditional_game | Crypto | 未公开 | 完整 | 1（0.00 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [x_dexter_q](https://dexterjie.github.io/2024/11/04/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF) |
| 斯内克 | Reverse | 未公开 | 完整 | 1（0.02 MB） | [fanshanng](https://fanshanng.cn/p/qwbs8) / [or4nge](https://cn-sec.com/archives/3364589.html) |
| 谍影重重5.0 | Misc | 未公开 | 完整 | 1（4.20 MB） | [W&M](https://blog.wm-team.cn/index.php/archives/85) / [xmcve](https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup) / [ihk-one](https://ihk-one.github.io/posts/2024-qiangwang-cup) |

### 统计

- 题目总数：**29**
- WP 完整度（以各文件 YAML 的 `完整度:` 字段逐题统计）：
  - **完整 24 篇**
  - **摘要 4 篇**：AbstractMaze、homomor_game、ez_vm、qroute
  - **仅题目描述 1 篇**：old_fashion_apache
  - 合计 29 篇，与题目数一致。
- 附件：**29 题共 30 个附件文件，合计 116.97 MB**；加上共享整包 `附件汇总\master_of_dfir.zip`（23.86 MB）后，整个目录 **141.05 MB**（90 个文件，含 README 与各题 WP）。
  - `Master of DFIR - Coffee` / `Master of DFIR - Phishing` 共用 `master_of_dfir.zip`（25,018,001 字节，MD5 `257aba697f91196d06dfd80c29138a9d`），
    按铁律「单题附件别重复存多份」统一存放于 `附件汇总\`，两个题目录的 `attachments\` 内只留一份 `附件位置.txt` 指路。
  - 最大附件：Playground `playground_0fc355826a425716ec93af569955da9c.zip`（70.45 MB）。
  - 全部 29 个题目的附件均已下载成功，无因超过 100 MB 或下载失败而降级为「仅记链接」的情况。

## 公众号线索

公开题解以公众号 / 战队博客为主，正文抓取情况如下：

| 标题 | 公众号 / 出处 | 链接 | 抓取情况 |
|---|---|---|---|
| 赛题记录 \| 2024强网杯WEB部分WP | 微信公众号 **Heihu Share** | https://cn-sec.com/archives/3352494.html | 已抓正文（cn-sec 转载），PyBlockly / Proxy 等 Web 题可用 |
| 橘子战报丨第八届强网杯Writeup By or4nge | **or4nge** 战队公众号（唯一 AK Misc 队伍） | https://cn-sec.com/archives/3364589.html | 已抓正文（86.8k 字），AbstractMaze / boxx / 21_steps / apbq / 谍影重重 / picky 等 |
| 强网杯 2024 By W&M | **W&M 战队**（原发博客，公众号亦同步） | https://blog.wm-team.cn/index.php/archives/85 ；转载 https://cn-sec.com/archives/3363093.html | 已抓正文（60.5k 字），覆盖 Web 7 / Pwn 3 / Reverse 2 / Misc 8 / Crypto 4 |
| 第八届强网杯 WriteUp | cn-sec 汇编 | https://cn-sec.com/archives/3354853.html | 已抓正文（57.5k 字） |
| 强网杯2024 线上赛 writeup | **星盟安全**（jaspersec） | https://jaspersec.top/posts/357825894.html | 已抓正文，PyBlockly / Playground / EzCalc / Proxy_revenge 详解 |
| 2024 强网杯S8 Pwn方向部分题解 | **先知社区** xz.aliyun.com | https://xz.aliyun.com/news/15636 | 已抓正文，baby_heap / chat_with_me / expect_number / qroute |
| 强网杯2024-Writeup | **xmcve** 博客 | https://blog.xmcve.com/2024/11/04/%E5%BC%BA%E7%BD%91%E6%9D%AF2024-Writeup | 已抓正文（83.5k 字），prpr / ez_vm / chat_with_me 最全 |
| 2024 强网杯 部分题解 | **S1uM4i** | https://blog.s1um4i.com/2024-QWBCTF | 已抓正文，electronic_game / ECRandom_game / remem / Playground 唯一来源 |
| 2024强网杯复盘 | **fanshanng** | https://fanshanng.cn/p/qwbs8 | 已抓正文，boxx / 斯内克 / mips |
| 强网杯2024 Re WriteUp | **Aaron** | https://aar0n3906.github.io/2024/11/28/%E5%BC%BA%E7%BD%91%E6%9D%AF2024%E9%83%A8%E5%88%86re | 已抓正文，solve2-apk 唯一来源 |
| 强网杯2024 线上赛 writeup（综合） | **ihk-one** | https://ihk-one.github.io/posts/2024-qiangwang-cup | 已抓正文（32.9k 字） |
| How2Heap实战——强网杯2024 baby_heap | **zjw1nd** | https://zjw1nd.github.io/2024/11/10/How2Heap%E5%AE%9E%E6%88%98%E2%80%94%E2%80%94%E5%BC%BA%E7%BD%91%E6%9D%AF2024babyheap | 已抓正文 |
| 强网杯2024 初赛 Crypto | **DexterJie** | https://dexterjie.github.io/2024/11/04/%E8%B5%9B%E9%A2%98%E5%A4%8D%E7%8E%B0/2024%E5%BC%BA%E7%BD%91%E6%9D%AF | 已抓正文，EasyRSA / 21_steps / apbq / traditional_game |
| qwb-2024-proxy-revenge-wp | **yllhwa** | https://blog.yllhwa.com/qwb-2024-proxy-revenge-wp/ | 仅抓到摘要页（1.8k 字），Proxy_revenge 思路可用 |

另有两条未能取到正文的线索（仅登记）：
- 《第八届强网杯 wp》（作者 GKD2019，CSDN 143496496）—— 站方反爬（521 + JS），未取得正文。
- 《2024强网杯 pwn部分 wp》CSDN `qq_62531518/146921342`、`2401_82808188/143518403`（Master of OSINT 部分）—— 同样被反爬拦截。

## 未获取清单

| 题名 | 缺口 | 说明 |
|---|---|---|
| old_fashion_apache（Pwn） | **无任何公开题解** | 全网检索（Bing / anysearch / GitHub / 各大战队博客）仅返回词典与仓库 README，确认公开 WP 缺失。目录内保留官方附件（9.96 MB Apache 源码树）与题面，WP 标注「公开题解未检索到」。 |
| homomor_game（Crypto） | **无任何公开题解** | BFV 同态题，所有已抓源均未收录。WP 依题面与附件参数（plain_modulus=163841 等）写了原理级分析，标为摘要。 |
| AbstractMaze（Misc） | 无完整脚本 | or4nge 的 PyQt 描点工具代码在 cn-sec 转载页里被压成单行（无换行/缩进），只能引用其文字结论，五关打法已完整记录。 |
| ez_vm（Reverse） | 无完整脚本 | 原作者只写了思路（trace + 手撕栈式 VM，最后一层查表多解需 `break`），附了一段 C 爆破代码开头，无完整 exp。 |
| qroute（Pwn） | exp 仅头部 | xz.aliyun 原文只贴了 exp 前几行 + 完整 gadget 偏移表，据此补全了 payload 结构但未验证远程。 |
| 全 29 题 | 分值 / 解出数 | 官方未公开线上赛逐题分值与解出数（README 只给题面），表格该列统一记「未公开」。 |
| 全 29 题 | 独立 exp 文件 | 题解脚本以代码块形式内嵌在各自 `<题名>_WP.md` 中，未拆出单独 `.py`／`.sage`／`.c` 文件，避免与 WP 内容重复存放。 |

## 采集与整理说明

- 题面与附件来源：GitHub [CTF-Archives/2024-qwbs8](https://github.com/CTF-Archives/2024-qwbs8) 的 README 与 Release `v0.1`（29 个 asset 全部下载成功，无 >100 MB 单文件）。
- 题解来源：上表 15 个公开源，均为真实抓取后转 Markdown（HTML→MD，保留代码块原样）。
- 铁律执行：无任何编造的解题步骤、exp 或 flag；来源之间冲突处（如 boxx 的 flag 两说、EasyRSA 的 flag 两说）已在对应 WP 里并列注明。
- 抓取时间：2026-12-13。
