# 长城杯 2024（第二届）· 决赛
> 第二届「长城杯」信息安全铁人三项赛（防护赛）总决赛，2025-04-28 福建福州（第八届数字中国建设峰会期间）。
> 官方附件仓库：[CTF-Archives/2025-ccb-final](https://github.com/CTF-Archives/2025-ccb-final)。注意仓库名按赛季起始年 2025 命名，赛事本身是第二届（2024-2025 赛季），归档在 `长城杯\2024\决赛`。

## 届次与目录说明
| 项目 | 内容 |
|---|---|
| 赛事 | 第二届长城杯防护赛总决赛（暨第十八届 CISCN 创新实践能力赛总决赛） |
| 时间 | 2025-04-28（第八届数字中国建设峰会） |
| 地点 | 福建省福州市 |
| 规模 | 84 所高校 100 支队伍、近 400 名学生，7 小时 CTF + 渗透 |
| 官方附件 | `CTF-Archives/2025-ccb-final`，10 个 Release asset + 仓库根 `whoami` |

**为什么放在 `2024/决赛`**：长城杯防护赛按赛季归档。第二届赛季为 2024-2025：初赛 2024-12、半决赛 2025-03、总决赛 2025-04。官方仓库 `2025-ccb-final` 按日历年份命名，但题属于第二届（2024 赛季起始），与本目录 `2024/初赛`、`2024/半决赛` 同届。

## 完整度统计
| 完整度 | 题数 |
|---|---|
| 完整 | 2 |
| 摘要 | 3 |
| 仅题目描述 | 9 |

方向分布：PWN 4 / Web安全 4 / 逆向工程 5 / ISW 1。

## 题目总表
| 方向 | 题名 | 完整度 | 附件 | 来源 |
|---|---|---|---|---|
| PWN | [ccb-dev](题目/ccb-dev/ccb-dev_WP.md) | 仅题目描述 | — | https://yxfzedu.com/article/12994 |
| PWN | [ez_orw](题目/ez_orw/ez_orw_WP.md) | 完整 | pwn-ez_orw.zip (4,865 B) | https://rocketmadev.github.io/2025/08/03/ccb.ez_orw<br>https://xz.aliyun.com/news/92001 |
| PWN | [interpreter](题目/interpreter/interpreter_WP.md) | 仅题目描述 | — | https://yxfzedu.com/article/12994 |
| PWN | [tiny_console](题目/tiny_console/tiny_console_WP.md) | 摘要 | pwn-tiny_console.zip (20,864,500 B) | https://yxfzedu.com/article/12994 |
| Web安全 | [Deprecated](题目/Deprecated/Deprecated_WP.md) | 完整 | web-Deprecated.zip (76,826 B) | https://asal1n.github.io/2025/05/04/2025 CCB final |
| Web安全 | [EzWebSite](题目/EzWebSite/EzWebSite_WP.md) | 仅题目描述 | web-EzWebSite.zip (32,300,865 B) | https://github.com/CTF-Archives/2025-ccb-final |
| Web安全 | [SolidRockMonitor](题目/SolidRockMonitor/SolidRockMonitor_WP.md) | 仅题目描述 | web-SolidRockMonitor.zip (19,363,186 B) | https://github.com/CTF-Archives/2025-ccb-final |
| Web安全 | [booklist](题目/booklist/booklist_WP.md) | 摘要 | — | https://asal1n.github.io/2025/05/04/2025 CCB final |
| 逆向工程 | [CrackMe](题目/CrackMe/CrackMe_WP.md) | 仅题目描述 | re-CrackMe.zip (15,552 B) | https://github.com/CTF-Archives/2025-ccb-final |
| 逆向工程 | [Time_Capsule](题目/Time_Capsule/Time_Capsule_WP.md) | 仅题目描述 | re-Time_Capsule.zip (3,687,150 B) | https://github.com/CTF-Archives/2025-ccb-final |
| 逆向工程 | [hillr](题目/hillr/hillr_WP.md) | 仅题目描述 | re-hillr.zip (109,213 B) | https://github.com/CTF-Archives/2025-ccb-final |
| 逆向工程 | [icrypt](题目/icrypt/icrypt_WP.md) | 仅题目描述 | re-icrypt.zip (1,531,452 B) | https://github.com/CTF-Archives/2025-ccb-final |
| 逆向工程 | [vm_challenge](题目/vm_challenge/vm_challenge_WP.md) | 仅题目描述 | re-vm_challenge.zip (17,880 B) | https://github.com/CTF-Archives/2025-ccb-final |
| ISW | [应急响应](题目/应急响应/应急响应_WP.md) | 摘要 | whoami (28,576 B); 仓库README.md (213 B) | https://github.com/CTF-Archives/2025-ccb-final |

## 官方附件清单（10 Release asset + 1 仓库文件）
| Asset | 大小 | 校验 |
|---|---|---|
| `pwn-ez_orw.zip` | 4,865 B | ZIP OK · 1 entry (`ez_orw`) |
| `pwn-tiny_console.zip` | 20,864,500 B | ZIP OK · 6 entry (`attachments/` + Dockerfile/game/zImage/start.sh/rootfs.cpio) |
| `re-CrackMe.zip` | 15,552 B | ZIP OK · 1 entry (`CrackMe`) |
| `re-hillr.zip` | 109,213 B | ZIP OK · 1 entry (`hillr.exe`) |
| `re-icrypt.zip` | 1,531,452 B | ZIP OK · 2 entry (`flag.jpg.icrypt`, `icrypt`) |
| `re-Time_Capsule.zip` | 3,687,150 B | ZIP OK · 2 entry (`Time_Capsule.zip`, `upx.zip`) |
| `re-vm_challenge.zip` | 17,880 B | ZIP OK · 1 entry (`vm_challenge`) |
| `web-Deprecated.zip` | 76,826 B | ZIP OK · 19 entry（Node.js 源码） |
| `web-EzWebSite.zip` | 32,300,865 B | ZIP OK · 3516 entry（经 gh-proxy 重下） |
| `web-SolidRockMonitor.zip` | 19,363,186 B | ZIP OK · 1 entry (`SolidRockMonitor-0.0.1-SNAPSHOT.jar`) |
| `whoami（仓库根）` | 28,576 B | 应急响应木马样本，官方 README 明写逆向可得 FLAG |

## 已确认技术要点
- **ez_orw（完整）**：ELF 内嵌 protobuf 描述符 → `analy.py` 导出 `.proto` → `protoc` 生成 binding → Ghidra 看结构体偏移；RC4 token 实现有 bug，需 gdb 让程序自己加密拿明文 UUID `87dd78e1-9025-4d57-9c2e-418608b3bbea`；seccomp filter 的 goto 目标行号超出 filter 长度导致沙箱装载失败，可直接 `execve`；可见字符 shellcode + PIE 泄漏完整 exp 见题 WP。
- **Deprecated（完整）**：JWT `algorithms` 同时含 RS256 与 HS256，但签发只用 RS256 → 拿公钥 `b3ec3db187fa955c_65537_x509.pem` 当 HMAC 密钥用 HS256 伪造 admin，注意字段名是拼错的 `priviledge`。
- **booklist（摘要）**：`/backup` 源码泄露 → `/404` SSTI（起点必须是 `error`）读 `config` 拿账号密码 → 任意文件上传 pickle 到 `books/` → `__reduce__` 里 `eval(__import__('o'+'s').system(...))` 写 `static/img/` 读 flag。
- **tiny_console（摘要）**：QEMU 内核题，附件 `zImage` + `rootfs.cpio` + `start.sh`，攻防点是 MMIO 寄存器偏移未校验（详见题 WP 的通用分析路径）。
- **interpreter / ccb-dev（仅题面）**：分别标「堆溢出构造」「protobuf-c field descriptor 四字段偏移」，官方 Release 无附件。
- **应急响应（摘要）**：官方根目录给木马 `whoami`，逆向可得 flag；同赛事半决赛 ISW 的通信密钥是 `sub_405EC9` 逐字节 XOR `0x69`，本题很可能同思路（未实跑）。

## 题解来源
| 来源 | 覆盖题目 |
|---|---|
| [RocketDev《长城杯 2025 决赛 - orw》](https://rocketmadev.github.io/2025/08/03/ccb.ez_orw) | ez_orw（完整 exp + 4 个关键点） |
| [《2025ciscn 决赛 ez_orw》](https://xz.aliyun.com/news/92001) | ez_orw（RWX 页初始化、可见字符检查） |
| [asal1n《2025 CCB final》](https://asal1n.github.io/2025/05/04/2025%20CCB%20final) | booklist（三漏洞链）、Deprecated（JWT 混淆伪造） |
| [yxfzedu 12994](https://yxfzedu.com/article/12994) | interpreter / orw / ccb-dev / tiny_console（四题速览；站点拒连，引用缓存要点） |
| [CTF-Archives/2025-ccb-final](https://github.com/CTF-Archives/2025-ccb-final) | 官方附件与题面说明 |

## 缺口与检索记录
- **6 题仅题目描述**：interpreter、ccb-dev、CrackMe、hillr、icrypt、Time_Capsule、vm_challenge、EzWebSite、SolidRockMonitor 中无任何公开题解的已标仅题面；其中 interpreter/ccb-dev/booklist 官方无附件。
- 检索过：`长城杯 2025 决赛 writeup`、`2025 CCB final <题名>`、`CISCN 长城杯 final` 多引擎，除上表 4 篇外无独立题解。
- `yxfzedu.com` 443 端口拒连（WinError 10061），只能引用已缓存要点；`rocketma.dev` 读超时，改用镜像 `rocketmadev.github.io` 抓取成功。
- `web-EzWebSite.zip` 直连多次截断（22MB→24MB→40MB 脏数据），最终经 `gh-proxy.com` 干净重下得 32,300,865 B / 3516 entry，`zipfile` 校验通过。

## 相邻阶段
- 上一阶段：[../半决赛/README.md](../半决赛/README.md)（第二届 AWDP + ISW）
- 同届：[../初赛/README.md](../初赛/README.md)、[../半决赛/README.md](../半决赛/README.md)
- 下一届（第三届）总决赛：[../../../2025/决赛/README.md](../../../2025/决赛/README.md)

## 目录约定
每题目录 `题目/<题名>/` 含 `<题名>_题目.md`（题面/附件说明）、`<题名>_WP.md`（YAML 头 + 分析）、`attachments/`（官方附件）。
