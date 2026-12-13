# 长城杯 2024（第二届）· 半决赛

> **本目录整理对象**：第二届「长城杯」网数智安全大赛（防护赛）暨第十八届 CISCN 创新实践能力赛 **半决赛**
> —— 2025-03-16 举行（线上分区赛形式，AWDP + ISW 双环节，各 4 小时）。
>
> 整理截止：**2026-12-13**。

---

## 一、届次核对（重要，勿混）

| 届次 | 初赛 | 半决赛 | 总决赛 |
|---|---|---|---|
| 第一届 | 2024 上半年 | 2024-04（smal1.black 有 WP） | — |
| **第二届（本目录）** | **2024-12（线上，24 题）** | **2025-03-16（AWDP+ISW）** | 2025-04-28 福州·第八届数字中国建设峰会 |
| 第三届 | 2025-12-28（线上，32 题） | 2026-03-22（AWDP，8 题） | 2026-04-28 福州·第九届数字中国建设峰会 |
| 第四届 | 2026-12-27 | 待公布 | 待公布 |

本目录按**赛季**归档：第二届赛季 = 2024-12 初赛 → 2025-03 半决赛 → 2025-04 总决赛，起始年在 2024，故归到 `2024\`。

## 二、赛制说明

半决赛为 **AWDP + ISW** 双环节，上半场与下半场各约 4 小时：

- **AWDP（Attack With Defense Plus）**：每队拿到同一批二进制，需要同时给出**攻击 exp**（打通靶机得分）与**防御补丁**（打补丁后攻击失效得分，同时己方靶机不能被别人打通）。补丁有字节数限制，不得改变文件长度。本届 Pwn 三题：`typo` / `prompt` / `post-quantum`。
- **ISW（综合渗透 / 应急响应）**：给一套内网靶场 + 一台被入侵主机镜像，要求从取证到横向到 getshell 全链路打穿。本届应急响应题 7 问。

## 三、题目总表

| 环节 | 题名 | 方向 | WP 完整度 | 附件 | 关键手法 |
|---|---|---|---|---|---|
| AWDP | typo | PWN | 摘要 | 未公开 | `snprintf` 参数位置反了 → 堆溢出；fix = NOP 掉 `call snprintf` |
| AWDP | prompt | PWN | 摘要 | 未公开 | `delete` 栈溢出；菜单用 `call rdx` 间接跳转；fix = NOP `call rdx` |
| AWDP | post-quantum | PWN | 摘要 | 未公开 | 加/解密函数各一处 `free` → UAF；fix = NOP 两处 `free` |
| ISW | ISW-应急响应 | ISW | **完整** | 未公开（虚拟机镜像） | 磁盘镜像取证 → `.viminfo` 定位木马 → `tcpdump` 抓 C2 → XOR 0x69 解通信密钥 |
| ISW | 渗透-ROP | 渗透 | 摘要 | 未公开 | 8081 取文件 → ROP 栈溢出 → 内网 65533 端口 |

**5 题**（AWDP 3 + ISW 2）。完整度：完整 **1** / 摘要 **4** / 仅题目描述 **0**。

## 四、完整度统计

| 完整度 | 数量 | 题名 |
|---|---|---|
| 完整 | 1 | ISW-应急响应（7 问中 5 问有 flag） |
| 摘要 | 4 | typo、prompt、post-quantum、渗透-ROP |
| 仅题目描述 | 0 | — |

## 五、ISW 应急响应 7 问答案表

| 题号 | 问题 | 答案 |
|---|---|---|
| 题目1 | 木马回连的主控端 IP:port 的 MD5 | `flag{59110f555b5e5cd0a8713a447b082d63}`（`192.168.57.203:4948`） |
| 题目2 | 驻留远控木马本体 MD5 | `flag{bccad26b665ca175cd02aca2903d8b1e}`（`/lib/systemd/systemd-agentd`） |
| 题目3 | 持久化下载者 MD5 | `flag{78edba7cbd107eb6e3d2f90f5eca734e}`（`system-upgrade.ko`） |
| 题目4 | 植入时的原始文件名 MD5 | `flag{9729aaace6c83b11b17b6bc3b340d00b}`（`.system_upgrade`） |
| 题目5 | 木马通信加密密钥 | `flag{ThIS_1S_th3_S3cR3t_fl@g}`（`sub_405EC9` 逐字节 XOR 0x69） |
| 题目6 | 分发服务器 getshell | 未获取（需内网代理） |
| 题目7 | 主控端服务器 getshell | 未获取（需内网代理） |

> 部分 WP 把 hex 写成大写（`flag{59110F555B5E5CD0A8713A447B082D63}`），平台大小写不敏感。

## 六、附件

**0 个附件文件已落盘**。原因：

- AWDP 三题（typo / prompt / post-quantum）的二进制是赛时按队下发，赛后未公开归档。
- ISW 环节下发的是整套虚拟机镜像（数 GB），无公开下载点。
- 官方仓库 `CTF-Archives/2025-CCB-CISCN-Semis` 是**第三届**（2026-03-22）的半决赛，不覆盖第二届。第二届半决赛在 CTF-Archives 无对应仓库（`2024-CCB-CISCN-Semis` 等命名均已验证 404）。
- `2025-ccb-final` 仓库是第二届**总决赛**（2025-04-28），与半决赛不是同一场。

各题 `attachments\` 内留 `附件说明.md` 记录这一结论。

## 七、来源（全部真实抓取）

| 来源 | 站点 | URL | 覆盖 |
|---|---|---|---|
| rbp | 博客园 | <https://www.cnblogs.com/r-b-p/p/18778871> | 三题 AWDP fix + ISW 题 1~4 flag、题面全文；赛区第四 |
| tryhackmyoffsecbox | GitHub Pages | <https://tryhackmyoffsecbox.github.io/Target-Machines-WriteUp/blog/2025CCB&CISCN-Semis-ISW> | ISW 题 1~5 全解，含 `sub_405EC9` 反编译与 XOR 解密脚本 |
| 落雨 saKura | GitHub Pages | <https://sakuraraindrop.github.io/2025/04/30/长城杯半决赛-应急响应+玄机-linux后门应急> | ISW 题 1~5（另一条路径）+ 玄机 linux 后门 11 问 |
| Yololololo | 博客园 | <https://www.cnblogs.com/Yolololo/p/18789478> | ISW R-Studio 镜像取证视角 |
| Alexander17 | 博客园 | <https://www.cnblogs.com/alexander17/p/19761028> | **第三届**半决赛，非本阶段，仅作对照 |

## 八、未获取清单

| 题名 | 缺什么 | 检索情况 |
|---|---|---|
| typo | 二进制 + 完整 exp | 只有 fix 描述，无程序本体 |
| prompt | 二进制 + 完整 exp | 只有 fix 描述（NOP `call rdx`） |
| post-quantum | 二进制 + 完整 exp | 只有 fix 描述（NOP 两处 free） |
| ISW 题 6 | 分发服务器 getshell flag | 原作者明确「不会挂代理进内网」未做完 |
| ISW 题 7 | 主控端 getshell flag | 同上 |
| 渗透-ROP | 65533 端口的 flag | 原作者脚本已写好但未执行 |

## 九、检索记录

- `CTF-Archives/2024-CCB-CISCN-Semis`、`2024-CCB-Semis`、`2024-CCB-CISCN`、`2024-CCB`：全部 404（`2024-CCB-CISCN-Quals` 存在，只覆盖初赛）。
- `api.github.com/*`：本机 IP 403 限流，靠 `github.com` 网页与 `codeload` 绕。
- 官方站 `ccb.itsec.gov.cn`：只发公告与获奖名单，不发题目。
- 公众号（wechat / sogou 引擎）：命中 `2025 长城杯 & 国赛 半决赛 ISW` 等，与上表来源重复，无新增。

## 十、相邻阶段

| 阶段 | 时间 | 目录 |
|---|---|---|
| 初赛 | 2024-12（线上） | `..\初赛\`（24 题，附件 44 MB） |
| 半决赛 | 2025-03-16 | 本目录 |
| 总决赛 | 2025-04-28 福州 | `..\决赛\` |
| 第三届初赛 | 2025-12-28 | `..\..\2025\初赛\`（32 题，附件 78 MB） |
| 第三届半决赛 | 2026-03-22 | `..\..\2025\半决赛\`（8 题，附件 44 MB） |
