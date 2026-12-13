---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: ghostpatch
方向: 取证
来源: CTF-Archives/CCB2026-Quals README + 官方附件
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# ghostpatch · 长城杯 2026 初赛 WP

## 题面

官方仓库仅登记题名、方向（取证）与解出队伍数 544，无文字题面。唯一附件是 `capture.pcap`（2,678,965 B）。

## 附件

```
ghostpatch_59b347d7ba71f9e26493a87161f9baf6.zip  (2,503,238 B)
└── capture.pcap   2,678,965 B
```

## 流量取证通用流程（基于题名与附件类型的分析方向）

题名 `ghostpatch` 直译为「幽灵补丁」，这类取证题在流量包里的常见考法是：**从 HTTP/HTTPS 流量里还原出被偷偷下发的补丁文件、脚本或后门 payload**，或者找出「打补丁前后」流量里的差异对象。

### 1. 摸清流量全貌

```bash
capinfos capture.pcap
tshark -r capture.pcap -q -z io,phs          # 协议层级统计
tshark -r capture.pcap -q -z conv,tcp        # TCP 会话列表
tshark -r capture.pcap -Y dns -T fields -e dns.qry.name   # 访问过的域名
```

先看协议分布：若以 HTTP 为主，重点做对象还原；若有大量 DNS，可能是 DNS 隧道外带；若有 SMB/SMB2，可能是横向移动。

### 2. 还原传输的文件对象

```bash
# 导出所有 HTTP 传输对象
mkdir -p exported && tshark -r capture.pcap --export-objects http,exported
file exported/*
```

对导出的每个文件 `file` 判类型，`sha256sum` 后跟公开样本哈希比对。题名里的 `patch` 很可能对应一个 `.patch` / `.py` / `.sh` / `.dll` 文件 —— 找到它通常就找到 flag 或下一步线索。

```bash
# 跟踪 HTTP 流，看完整请求响应
tshark -r capture.pcap -q -z follow,tcp,ascii,0
```

### 3. 找「消失/隐藏」的痕迹

`ghost` 提示可能有被删除或伪装的对象：

- 检查 HTTP 响应里的 `Content-Type` 与文件实际类型是否不符（伪装成 image 的 exe/脚本）。
- 搜 pcap 里的可打印串：`strings -n 6 capture.pcap | grep -Ei 'flag|patch|ghost|passwd|cmd|powershell'`。
- 若流量里有 base64 / hex 编码块，尝试提取解码。
- 若有 TCP 流含非标准端口的大流量，用 `tshark -z follow,tcp,raw` 导出后 `binwalk` 看有无嵌套文件。

### 4. 拼出 flag

flag 可能在：还原出的补丁文件注释里、某条 HTTP 请求的 URI 参数里、或藏在特定包的 payload（如 ICMP tunnel 的 data 字段）。

```bash
tshark -r capture.pcap -T fields -e ip.src -e ip.dst -e tcp.len | sort | uniq -c | sort -rn | head
```

## 状态

`完整度: 仅题目描述` —— 官方无文字题面，也未检索到公开题解。上面是纯流量取证题的通行手法，不代表已复现的结论。附件 `capture.pcap` 已落盘（2,678,965 B），可直接按步骤实操。

## 参考

- 官方仓库：<https://github.com/CTF-Archives/CCB2026-Quals>
- 附件本体：`attachments/ghostpatch_...zip`（内含 `capture.pcap`）

