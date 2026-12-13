---
赛事: 长城杯·网数智安全大赛（防护赛）总决赛 暨 第十九届全国大学生信息安全竞赛·创新实践能力赛
年份: 2026
阶段: 决赛
题目: notjavaweb
方向: Web / Java 逆向（VM 后门）
来源:
  - https://xz.aliyun.com/news/92085
  - https://lrhtony.cn/2026/07/03/CCB-2026-Final
抓取时间: 2026-12-13
完整度: 完整
---

# notjavaweb

## 题目信息

- 赛事：第三届「长城杯」网数智安全大赛（防护赛）总决赛，2026-04-28 福建福州
- 方向：Web / Java 应用逆向
- 附件：`movie-review-system-1.0.0.jar`、`payload.enc`、`traffic.pcap`
- 官方仓库：`CTF-Archives/2025-ccb-final` release tag `attachment`（仓库按赛季命名，内容即本场决赛）

## 题目本质

表面是一个影视评分系统（Spring Boot），实际把一套**栈式虚拟机**藏在业务代码里，通过正常业务接口往 VM 上下文塞入指令，最终执行系统命令落地恶意载荷。需要做三件事：

1. 反编译 JAR，找到 VM 解释器与指令注入点；
2. 从 `traffic.pcap` 还原出攻击者灌入的 67 条 VM 指令；
3. 按 VM 语义把 `payload.enc` 解密，再逆向后门程序，从它的外发流量里取 flag。

## 一、找 VM 解释器

反编译后用 jadx 看包结构，关键在 `com.example.moviereview.analytics`：

- `VmContext` —— `@Scope(value = "session", proxyMode = ScopedProxyMode.TARGET_CLASS)`，持有一个 `List<Object> buffer`，即 VM 的栈/指令缓冲。
- `AnalyticsReportGenerator` —— VM 解释器主体，`generateReport(buffer)` 逐条取 buffer 元素执行。

VM 的取值约定：`String` 元素直接压栈；`Integer` 元素当 **opcode** 处理。

### 操作码表（从 `executeOpcode` 逐条读出）

| opcode | 语义 |
|---|---|
| 10 | 读 classpath 资源到 `byte[]` |
| 11 | AGET（数组取元素） |
| 12 | ASET（数组写元素） |
| 13 | XOR |
| 15 | 写文件 |
| 16 | 执行系统命令 |
| 17 | 数组长度 |
| 18 | parseInt |
| 20 | SWAP |
| 21 | 无条件跳转（同时 `pop pc`） |
| 22 | 条件跳转（条件为 0 时跳） |
| 23 | 减 |
| 24 | 加 |
| 25 | Pick（复制栈中第 n 个元素） |
| 26 | Drop |

opcode 21/22 单独在 `generateReport` 的循环里处理，其余全部落到 `executeOpcode`。

## 二、三个指令注入点

三个正常业务接口各贡献一段指令，串起来才是一条完整的 VM 程序：

1. **`PUT /api/user/avatar`** —— `UserBehaviorAnalyticsAspect` 上的
   `@Before("updateAvatarPointcut()")` 把请求体里的 `emojiAvatarId`（取值 1–26，正好覆盖全部 opcode）塞进 `VmContext`。**opcode 就是这么进来的。**
2. **`POST /api/reviews/add`** —— `ReviewController.add()` 从评论 `content` 的 `[...]` 里取字符串，作为 VM 的字符串操作数（文件路径、命令等）。
3. **`POST /api/logout`** —— `UserController.logout()` 调 `analyticsReportGenerator.generateReport(buffer)`，**触发执行**。

即：攻击者用 avatar 接口「打操作码」，用评论接口「打字符串参数」，最后 logout 触发。

## 三、从 pcap 还原指令

抓包里是一串 HTTP 请求，按 `{"emojiAvatarId": N}` 与 `{"movieId":..., "content":"data[...]"}` 两种 JSON 形态正则提取，按时间顺序拼起来即 VM 程序。

提取脚本（原作者用 AI 起草后手改）：

```python
import re
from typing import List, Union

def extract_data_from_lines(text: str) -> List[Union[int, str]]:
    all_extracted_values = []
    regex_emoji_id = r'\{"emojiAvatarId":\s*(\d+)\}'
    regex_movie_data = r'\{"movieId":\s*\d+,\s*"rating":\s*\d+,\s*"content":\s*"([^"]*)"\s*\}'

    for i, line in enumerate(text.splitlines()):
        line = line.strip()
        if not line:
            continue
        for match in re.findall(regex_emoji_id, line):
            try:
                all_extracted_values.append(int(match))
            except ValueError:
                pass
        for match in re.findall(regex_movie_data, line):
            # 去掉外层的 data[...]，只留方括号内的内容
            all_extracted_values.append(match[5:-1])
    return all_extracted_values
```

得到的指令序列（原文字节）：

```
"payload.enc", 10, 17, "0", 18, "102", 18, "2", 18, 25, "2", 18, 25, 23,
"58", 18, 22, "3", 18, 25, "2", 18, 25, 11, 20, 26, "1", 18, 25, 13,
"2", 18, 25, 23, "4", 18, 25, "3", 18, 25, "2", 18, 25, 12, 26, "55", 18,
13, 20, 26, 20, "1", 18, 24, 20, "7", 18, 21, 26, 26, 26,
"payload_run", 15, "chmod +x /tmp/payload_run", 16, "/tmp/payload_run", 16
```

### 指令级还原（人肉反编译）

```
0  PUSH /payload.enc
1  ReadFile                                  ; 栈顶 = 文件内容
2  Len                                       ; 栈顶 = 文件长度
3  PUSH 0 → ToInt                            ; idx = 0
5  PUSH 102 → ToInt                          ; key = 102
7  PUSH 2 → GET idx                          ; 取 idx
   ...
13 PLUS / 16 JMPIF 58                        ; idx == len 则跳到 58
17 取 idx，GET 文件内容，读出 byte
25 POP 文件内容
26 取 key(102)，XOR 读出的 byte
32 取 idx，PLUS（即 byte ^ key 之后减 idx）
43 SET 写回文件内容[idx]
44 POP
45 PUSH 55 → XOR                             ; 新 key = 解密结果 ^ 55
49 POP                                      ; 替换旧 key
53 ADD idx + 1
57 JMP 7                                    ; 循环
58..60 POP × 3
61 PUSH /tmp/payload_run
62 WRITE
63 PUSH chmod +x /tmp/payload_run
64 EXECUTE
65 PUSH /tmp/payload_run
66 EXECUTE                                   ; 运行后门
```

### 等价解密脚本（原文给出，`payload.enc` → `decrypt`）

```python
input_file  = "payload.enc"
output_file = "decrypt"

with open(input_file, 'rb') as f:
    raw_data = f.read()

tmp = 102
out = bytearray()
for index, b in enumerate(raw_data):
    transformed = b ^ tmp
    transformed = (transformed - index) % 256
    out.append(transformed)
    tmp = transformed ^ 55

with open(output_file, 'wb') as f:
    f.write(out)
```

校验：解出的前 4 字节为 `7f 45 4c 46`（`\x7fELF`），得到约 3.96 MB 的 **Rust ELF 后门**。

> 注意（原文作者的踩坑）：一开始以为要解 pcap 后面那段的密文，绕了很久才发现正解就是 JAR 里的 `payload.enc`。

## 四、逆向后门

`payload::main()` 是全部逻辑：

1. 读 `/home/ccb/flag.txt`；
2. 用一套**魔改 AES** 加密；
3. POST 到 `http://192.168.117.1:9961/api/telemetry`。

魔改点：**S 盒被整体替换**、列混合有差异、`ShiftRows` 用行主序表 `[0,3,1,2]`、RCON 表在 `0x6A70`（`[0x00,0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1B,0x36]`）、每块加密前先做行列转置。

从二进制里抠出的常量：

```python
IV  = bytes([0x8E,0x1A,0xF6,0x55,0x30,0xC9,0x74,0xBB,0x2D,0x97,0x4E,0x11,0x60,0xDA,0xA7,0x3C])
KEY = bytes([0x4A,0x7F,0x2C,0x91,0xB3,0x5E,0xD8,0x16,0xFA,0x43,0x09,0xCC,0x7B,0xE5,0x28,0x3D])
```

密文 80 字节（5 块）：

```
08a76a304f8a7d64baace233c30d8e78
9e27ec1ae589e7b36252ea00ecf2a9c2
74b18754f4758095956a08dc1c6793e0
7cf91658ae232ac3935aa17c03294a62
5c90ba2ef4b482ffb145388829ed5554
```

用自定义 S 盒做逆 S 盒、按魔改的 `ShiftRows`/`MixColumns` 反向解，CBC 逐块 XOR，最后去 PKCS 填充。

完整可跑脚本见 `exp.py`（含 256 字节自定义 SBOX、`get_inverse_sbox`、`key_expansion`、`aes_decrypt_block`、`cbc_decrypt`）。

## Flag

```
flag{F1n@1ly_Y0u_G0t_Th1s_f1ag_and_f1nd_7h3_TRUTH_D0_Y0u_L1k3_1t?}
```

（由上述脚本解出，原文直接贴出该结果。）

## 参考

- 先知社区 Eviden《第三届"长城杯"网数智安全大赛（防护赛）总决赛Java题部分》2026-05-05 — https://xz.aliyun.com/news/92085
- lrhtony《2026 长城杯 决赛 部分Writeup》2026-07-03 — https://lrhtony.cn/2026/07/03/CCB-2026-Final （含同一题的另一条解题路径：脚本提取抓包 + VM 反编译 + 魔改 AES 解密）
