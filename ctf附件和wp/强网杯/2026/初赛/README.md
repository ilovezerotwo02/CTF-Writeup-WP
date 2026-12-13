# 强网杯 2026（第十届）· 初赛（线上赛）

> 官方赛程：线上赛 **2026-10-31 ~ 11-01**（第十届“强网杯”全国网络安全挑战赛，郑州）
> 线上赛规模：3206 支战队、14196 人报名；线上赛前 32 名进入线下赛（决赛）

## 目录约定

```
初赛\
  题目\<题名>\
      <题名>_WP.md        YAML 头 + 题目描述 + WriteUp
      <题名>_题目.md       平台原始题目描述
      exp.py / solve.py …  题解脚本（文件名保持原样）
      attachments\         平台原始附件
      refs\                对照梗概/本地笔记版 WP/附件说明
```

## 来源

- GitHub [ThanatosXingYu/qwb2026s10_writeups](https://github.com/ThanatosXingYu/qwb2026s10_writeups)：41 题全量 WriteUp + exp + 原始附件（主来源）
- GitHub [CTF-Archives/2026-qwbs10-quals](https://github.com/CTF-Archives/2026-qwbs10-quals)：官方题面汇总（附件见 Releases）
- GitHub [ruidexiaomi/qwb2026-ctf-writeups](https://github.com/ruidexiaomi/qwb2026-ctf-writeups)：404NotFound 战队 6 题题解（对照）
- 本地笔记 `ctf附件和wp\强网杯\2026\`：babel/babysilent/babystar/easytl/oldsvr/ELFStudy/license/cwp/ezcms/ezphp/frozen/vmshare 的原始素材与自写 WP（已并入 `refs/` 与 `attachments/`）

## 题目总表（41 题）

| 方向 | 题目 | 完整度 | 附件 | 脚本 | refs |
|---|---|---|---|---|---|
| Misc | 0perator | 完整 | 0 | 3 | 0 |
| Misc | Dreambound | 完整 | 1 | 2 | 1 |
| Misc | NeuronShuffle | 完整 | 1 | 1 | 1 |
| Misc | 宇宙微波背景辐射 | 完整 | 0 | 1 | 1 |
| Misc | 谍影重重7 | 完整 | 0 | 1 | 0 |
| Misc | 问卷调查 | 仅题目描述 | 0 | 0 | 0 |
| Crypto | crp-11741 | 仅题目描述 | 1 | 0 | 1 |
| Crypto | crp-12025 | 完整 | 1 | 1 | 1 |
| Crypto | frozen | 完整 | 4 | 1 | 2 |
| Crypto | hoRRibleRing | 完整 | 1 | 1 | 1 |
| Crypto | vmshare | 完整 | 14 | 1 | 2 |
| Crypto | zkRSA | 完整 | 1 | 1 | 1 |
| Reverse | ELFStudy | 完整 | 5 | 2 | 2 |
| Reverse | firmware | 完整 | 1 | 1 | 1 |
| Reverse | license | 完整 | 7 | 2 | 2 |
| Pwn | Babyv8 | 完整 | 1 | 1 | 1 |
| Pwn | Blackout | 完整 | 1 | 1 | 1 |
| Pwn | CanonicoPWN | 完整 | 0 | 2 | 0 |
| Pwn | HESEUS | 完整 | 0 | 1 | 0 |
| Pwn | Ironclad | 完整 | 1 | 1 | 1 |
| Pwn | What The Fox! | 完整 | 1 | 1 | 1 |
| Pwn | babel | 完整 | 4 | 1 | 2 |
| Pwn | babyark | 完整 | 2 | 1 | 1 |
| Pwn | babysilent | 完整 | 6 | 1 | 2 |
| Pwn | babystar | 完整 | 4 | 1 | 1 |
| Pwn | bad_puppet | 完整 | 1 | 1 | 1 |
| Pwn | drywell | 完整 | 1 | 1 | 1 |
| Pwn | easytl | 完整 | 3 | 1 | 3 |
| Pwn | ez_qemu | 完整 | 1 | 1 | 1 |
| Pwn | hexachord | 完整 | 0 | 0 | 0 |
| Pwn | oldsvr | 完整 | 6 | 1 | 2 |
| Pwn | shadowledger | 完整 | 1 | 1 | 1 |
| Web | BlindReview | 仅题目描述 | 0 | 0 | 0 |
| Web | Crack a Little Smile | 完整 | 0 | 1 | 0 |
| Web | cwp | 完整 | 2 | 1 | 3 |
| Web | ezcms | 完整 | 2 | 1 | 2 |
| Web | ezphp | 完整 | 4 | 1 | 1 |
| Web | ezstar | 完整 | 0 | 1 | 0 |
| Web | fault_web_and_fault_hash | 完整 | 0 | 1 | 0 |
| Web | vaultlink | 完整 | 0 | 1 | 0 |
| Web | vaultlink_revenge | 完整 | 0 | 1 | 0 |

**统计**：完整 38 题，仅题目描述 3 题；合计 41 题。

## 缺口说明

- `crp-11741`（Crypto）、`问卷调查`（Misc）、`BlindReview`（Web）：公开题解未解出/未检索到，仅保留题目描述与附件，`完整度: 仅题目描述`。
- `hexachord`（Pwn）：无附件（平台本题无附件下发），仅 WriteUp + exp。
- `宇宙微波背景辐射`（Misc）：附件为百度网盘大文件（`https://pan.baidu.com/s/1tnC7YI1kQ2m4OA_IInAUzg` 提取码 GAME），未下载，WriteUp 内含复现脚本。
- `babystar`（Pwn）、`BlindReview`（Web）、`HESEUS`/`CanonicoPWN`（Pwn）：平台无附件，仅远程环境。

## 公众号线索

- 「星宇Sec」《第十届“强网杯”全国网络安全挑战赛初赛PWN WP（一）》 → 转载于 <https://blog.h-acker.cn/5688.html>
- 其他公众号同题 WP 与上表 GitHub 来源内容重叠，未重复收录。

## 其他公开题解（对照，未逐篇拆入）

- 先知社区《2026强网杯部分题目题解及相关知识点》 <https://xz.aliyun.com/news/93394>
- Lufer《第十届“强网杯”WP》 <https://coder.lufer.cc/2026/11/第十届强网杯wp/>
- hehaowen《2026年第十届“强网杯”网络安全大赛》 <https://www.hehaowen.com.cn/2026/qwb>
- mu2he's blog《强网杯》 <https://mu2he.me/post/强网杯/>
