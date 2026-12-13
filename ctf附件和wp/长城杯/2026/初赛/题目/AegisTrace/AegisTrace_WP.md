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

# AegisTrace · 长城杯 2026 初赛 WP

## 题面

见 `AegisTrace_题目.md`（附件 README.txt 原文）：从边缘网关遥测流量里恢复握手材料，逆向 stripped 的遥测集中器二进制理解协议与对象完整性校验，最终让服务读出 `/flag`。线上服务监听 9999 端口。

## 附件（已全部落盘并校验）

```
AegisTrace_d54df99734d94177f56e1979c2cdedc0.zip  (1,079,386 B)
├── README.txt                 497 B     官方题面
├── aegis_telemetry.pcap       10,579 B   异常遥测流量（小包，可完整跟 TCP 流）
├── aegis_service              18,576 B   远程服务同款 stripped ELF
├── libc.so.6               2,125,328 B   参考运行库
└── ld-linux-x86-64.so.2       236,616 B   参考加载器
```

## 分析路径（基于官方题面的通行手法，非已验证 exp）

题目自己把解题链拆成了三段，照着做即可：

### 1. 从 pcap 恢复握手材料

`aegis_telemetry.pcap` 只有 10 KB，直接 `tshark -r aegis_telemetry.pcap -T fields -e tcp.stream` 列出流，再对每条流 `tshark -q -z follow,tcp,ascii,<id>` 还原载荷。

题面里的「握手材料」通常是：客户端先发一个 nonce / 公钥 / session id，服务端回一个带签名的响应。重点找**第一次交互**里的定长字段（16/32 字节的随机值），它们往往就是后续协议的密钥或认证 token。

```bash
tshark -r aegis_telemetry.pcap -Y "tcp.len>0" -T fields -e frame.number -e tcp.srcport -e tcp.dstport -e tcp.payload
```

### 2. 逆向 stripped ELF 理解协议

`aegis_service` 只有 18 KB 且被 strip，符号表为空。定位 `main` 的办法：

- `strings -tx aegis_service` 找题面相关串（端口、错误提示、协议魔数），记下**文件偏移**，再用 `readelf -S` 把偏移换成虚拟地址。
- IDA 里从 `start`（`_start`）跟 `__libc_start_main` 的第一个参数就是 `main`。
- 有了 `main` 后，重点看 `recv`/`read` 之后的分支：协议 magic 比较、长度校验、以及**对象完整性校验**。

给出 `libc.so.6` 与 `ld-linux` 说明出题方希望本地起同版本环境复现：

```bash
# 用题目给的 loader 与 libc 起服务，保证偏移一致
./ld-linux-x86-64.so.2 --library-path . ./aegis_service
```

### 3. 绕过对象完整性校验

题面明示存在「对象完整性校验」——常见实现有两类：

- **校验和 / CRC**：对结构体算 CRC32 或简单累加，与随包字段比对。若校验只覆盖部分字段，改**未被覆盖的字段**（如长度、指针）即可。
- **签名 / HMAC**：用握手阶段恢复的密钥做 HMAC。若密钥来自第 1 步的 pcap，那么这就是「恢复握手材料」的意义 —— 拿它签一个恶意对象。

绕过点一般在：校验函数只检查 header 而 body 可控；或比较用 `strncmp` 且长度来自用户（可用 `\x00` 截断，参照长城杯半决赛 easy_rw_revenge 的 md5 `strcmp` 提前结束手法）。

### 4. 读 /flag

最终利用通常是构造一个反序列化 / 对象释放 / 路径可控的请求，让服务把 `/flag` 内容回显。把第 1 步恢复的握手材料填进协议头、第 3 步绕过完整性校验，即可向 9999 端口发恶意请求。

## 状态

`完整度: 仅题目描述` —— 官方题面、附件、协议三段链路都明确，但**没有检索到公开的完整题解或 exp**。上面是严格基于题面（「从流量包恢复握手材料 → 逆向协议与对象完整性校验 → 读 /flag」）给出的分析路径，不代表已复现的漏洞或 flag。附件本体已落盘，可直接按步骤实操。

## 参考

- 官方题面：`attachments/AegisTrace_...zip` 内 `README.txt`（497 B）
- 官方仓库：<https://github.com/CTF-Archives/CCB2026-Quals>

