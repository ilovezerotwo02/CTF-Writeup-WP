# 附件汇总（决赛 / 线下赛）

**本目录为空**：决赛（线下赛）全部赛题附件均未落地。

## 未落地原因

1. 官方未在 GitHub 发布决赛附件；
2. `CTF-Archives/2025-qwbs9-final` 仓库**只有一份 583 字节的 README**，内容是网盘与密码说明，无 Release、无附件本体；
3. 附件实际共享于百度网盘：`https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw` （需百度网盘客户端 + 登录，本机未下载）。

## 网盘内密码（照抄 CTF-Archives README 原文）

| 对象 | 密码 |
|---|---|
| RW 题目压缩包 | `qwb2025_433db40863f4297994e976ae96c78344` |
| AWDU-fox 压缩包 | `qwb2025_0beada07e3af90ad163525043a08a425` |
| WhatIf 虚拟机 | `nguyen2002` |
| monotint 展示机 | CPU Intel 14gen；允许选手自选方式证明 RCE |

## 唯一有内容的题目附件

`..\题目\somebox\attachments\` 内含 somebox 出题人官方题解仓库的两份文件：

| 文件 | 大小（字节） | 来源 |
|---|---|---|
| `QWB2025-somebox_README.md` | 10,842 | https://github.com/TLD1027/QWB2025-somebox |
| `decode.rs` | 2,547 | 同上 |

这两份**不是赛方原始附件**，而是出题人公开的题解材料（README 说明题目 5 步设计，`decode.rs` 是流密码解密器的完整源码）。

## 需要补齐时的路径

1. 从网盘下载 `强网杯2025赛题` 包（另有一份镜像：`https://pan.baidu.com/s/11tf5X-WLiHr7iaxw7P10zQ?pwd=v4jw`，提取码 `v4jw`），
2. 用对应密码解压，按题名放回 `..\题目\<题名>\attachments\`，
3. 更新 `..\README.md` 第 5、6 节。
