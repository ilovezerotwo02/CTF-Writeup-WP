---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: AegisTrace
方向: 取证 / PWN
来源: CTF-Archives/CCB2026-Quals README + 官方附件
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# AegisTrace · 长城杯 2026 初赛

- 方向：取证 + PWN（流量恢复 + stripped ELF 逆向 + 对象完整性校验绕过）
- 解出队伍数：245
- 附件：`attachments/AegisTrace_d54df99734d94177f56e1979c2cdedc0.zip`（1,079,386 B）

## 官方题面（附件 README.txt 原文）

> AegisTrace
>
> 你接手了一段来自边缘网关的异常遥测。附件里有一份流量包和一个被剥离符号的遥测集中器二进制。
>
> 线上服务监听 9999 端口。你需要从流量包里恢复握手材料，再逆向二进制理解后续协议和对象完整性校验，最后利用服务读取 /flag。
>
> 文件：
> - `aegis_telemetry.pcap`：异常遥测流量包
> - `aegis_service`：远程服务同款 stripped ELF
> - `libc.so.6` / `ld-linux-x86-64.so.2`：本题环境参考运行库

## 附件清单

| 文件 | 大小 |
|---|---|
| README.txt | 497 B |
| aegis_telemetry.pcap | 10,579 B |
| aegis_service | 18,576 B（stripped ELF） |
| libc.so.6 | 2,125,328 B |
| ld-linux-x86-64.so.2 | 236,616 B |

详细的攻击链分析见 `AegisTrace_WP.md`。
