# 长城杯 2026 · 半决赛（索引桩）

> **归档位置**：第三届「长城杯」网数智安全大赛（防护赛）本届半决赛的完整题面、WP、附件
> 已归档到 `..\..\2025\半决赛\`（按赛季归档，官方仓库名为 `2025-CCB-CISCN-Semis`）。
> 本目录只保留索引，方便按年份检索。

- 赛事：第三届「长城杯」网数智安全大赛（防护赛）· 第十九届 CISCN 创新实践能力赛
- 时间：**2026-03-22**，线下六大赛区同步（辽宁 / 浙江 / 湖北 / 广东 / 重庆 / 陕西）
- 赛制：**AWDP**（Attack With Defense Plus），每题同给「攻击描述」与「防御描述」
- 晋级：各赛区前 25 名，共 150 队进总决赛
- 题目数：**8**
- 主档目录：`..\..\2025\半决赛\`
- 整理截止：2026-12-13

> **为什么放 2025 下**：官方仓库名是 `2025-CCB-CISCN-Semis`，赛季起始于 2025 年 12 月（初赛 2025-12-28），按赛季归档与官方一致；同届初赛 `2025-CCB-CISCN-Quals` 也在 `2025\` 树下，归放更连贯。同一批附件（含 `UpNodeTrap.zip` 43 MB）放两处会造成哈希与大小两份维护，迟早不同步。故 2025 侧为唯一主档，本目录只留索引。

---

## 题目总表

| 题名 | 方向 | 解出数 | WP 完整度 | 附件 |
|---|---|---|---|---|
| easy_time | Web（Flask + Apache/PHP） | 未公布 | **完整**（含 exp） | `easy_time.zip` ✔ 38,320 B |
| wso2 | Web（Java / SOAP / H2） | 未公布 | **完整**（原理链完整，无 exp） | `wso2.zip` ✘ 未下全 |
| IntraBadge | Web（Flask + Redis + Jinja2） | 未公布 | **完整**（含 exp） | `IntraBadge.zip` ✔ 7,125 B |
| MediaDrive | Web（PHP / iconv） | 未公布 | **完整** | `MediaDrive.zip` ✔ 8,909 B |
| minidb | Pwn | 未公布 | **完整**（含 exp，两套解法） | `minidb.zip` ✔ 926,240 B |
| easy_rw_revenge | Pwn | 未公布 | **完整**（含 exp，两套解法） | `easy_rw_revenge.zip` ✔ 1,078,870 B |
| UpNodeTrap | Pwn/Web（Node） | 未公布 | **完整**（含 exp） | `UpNodeTrap.zip` ✔ 43,048,255 B |
| catchme | Pwn | 未公布 | **完整**（含 exp，两套解法） | `catchme.zip` ✔ 861,972 B |

AWDP 赛制不公布每题解出队伍数（按轮次积分排名），故「解出数」列统一记「未公布」。

## 完整度统计

| 完整度 | 数量 | 题目 |
|---|---|---|
| **完整** | **8** | easy_time、wso2、IntraBadge、MediaDrive、minidb、easy_rw_revenge、UpNodeTrap、catchme |
| 摘要 | 0 | — |
| 仅题目描述 | 0 | — |

附件：**9/10 已获取，合计 46,148,074 B ≈ 44.0 MB**；唯一缺失 `wso2.zip`（多次下载为 0 字节，内层两层加密压缩，体积较大，GitHub 直连不稳定）。
另 `update_demo.zip`（2,548 B）是 AWDP 打补丁流程演示包，**非赛题**，归在 `题目\_update_demo\attachments\`。

## 关键手法速览

| 题名 | 关键手法 |
|---|---|
| easy_time | Cookie `visited=yes` + 任意 `user` 绕过登录；`safe_extract_zip` 三防御全项目未调用 → `safe_upload` ZipSlip 写入 `/var/www/html/shell.php`；`fetch_remote_avatar_info` 未调 `_host_is_public` → SSRF 全量回显 |
| wso2 | SOAP 管理接口 `NDataSourceAdminService.testDataSourceConnection` → `RDBMSDataSourceReader` 只拦 `;init=` → H2 文件读写绕 validationQuery 长度限制 |
| IntraBadge | `Cookie: user=admin`（`safe_key` 只做正则规范化）→ `/avatar` 存 `redis://` → Redis SSRF；`/preview` 传闭包函数进模板上下文 + `|safe` → Jinja2 `do_attr` CVE-2025-27516 逃逸 |
| MediaDrive | `preview.php` 反序列化控 `basePath`/`encoding` → `iconv //IGNORE` 在 WAF 之后执行（TOCTOU 绕 `flag`）+ CVE-2024-2961 `ISO-2022-CN-EXT` 输出向无边界检查堆溢出 |
| minidb | 事务分支 `free(old_ptr)` 不走 `dec_ref` + `tx_start` 不 memset → 对 freed tcache chunk 的稳定写；两条路线：house of cat / 任意分配 + fake FILE |
| easy_rw_revenge | `add:-1` 使 `malloc` 失败但旧指针不清 → UAF；鉴权 md5 `strcmp` 遇 `\x00` 提前结束（用户名 `aaabUYkl` / `OnkI` 两种命中）；两条路线：largebin→house of cat / tcache→栈 + `sendfile` ORW |
| UpNodeTrap | `pwn` 就是 Node v25.8.0（`./pwn -p 'process.version'`）；`/upload` 的 `path.join(uploadsDir, filename)` 无校验 → `../index.html` 任意写；首页每请求重读盘 |
| catchme | UAF，`inspect`/`engrave` 只落 `ptr+8`；两条路线：house of storm（需堆地址 `0x56` 开头）/ unsorted+largebin 打 `__free_hook` |

## 命名与别名

| 官方/附件名 | 别称 | 出处 |
|---|---|---|
| `broken_manager.zip` | `broken_message` | 先知 91900 用 `broken_message`；附件名与博客园 Alexander17 用 `broken_manager`。主档题目录取 `broken_message\`，`attachments\` 里放 `broken_manager.zip` |

---

## 完整内容

题面原文（八题攻击/防御描述逐字）、各题 WP（含 `exp.py`）、附件逐项实测大小、公众号/博客线索表、未获取清单，全部在：

- **`..\..\2025\半决赛\README.md`**
- **`..\..\2025\半决赛\题目\`**（broken_message / catchme / easy_rw_revenge / easy_time / IntraBadge / MediaDrive / minidb / UpNodeTrap / wso2 / _update_demo）

年度届次辨析与本目录归位规则见 `..\README.md`。
