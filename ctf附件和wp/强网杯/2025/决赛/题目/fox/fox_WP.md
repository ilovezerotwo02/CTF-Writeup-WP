---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: fox
方向: Web
来源: https://nvme0n1p.dev/posts/2025-qwb-final, https://github.com/CTF-Archives/2025-qwbs9-final, https://nese.team/awards/2025
抓取时间: 2026-12-13
完整度: 摘要
---

# fox / AWDU · Web

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（「溴化锂的笔记本」）与赛事说明还原的信息。

## 题目形态

- AWDU（Attack With Defence Ultra）方向，PHP 站点，提供 `index.php` 与 `plus/` 插件目录。
- AWDU 赛制为回合制：攻击方拿分，同时需修补自己靶机上的同一漏洞（修好才能守住分）。
- 附件压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`（见决赛网盘）。

## 目标

从靶机读出 `/flag`（多个 flag 文件位于文件系统根目录下）。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。

## 分析

公开题解给出两个洞：

### 洞 1：`plus/download/file` 任意文件读（路径穿越）

```python
r.post(f"http://{ip}:{port}/index.php/plus/download/file",
       data={"name": "../../../../../../../../../flag"}).text
```

- 参数 `name` 直接拼进文件路径，无过滤 → 用 `../` 穿越到根目录读 flag。
- 关键点：`name` **必须走 POST**。GET 请求会被前置的防火墙/WAF 拦掉，POST body 里的参数不检查。修复方式也直接对应：把 POST 方法收掉（只允许 GET）即可封堵，但这会破坏功能，AWDU 里要看怎么权衡分数。

### 洞 2：Zipdown 解压任意写

站点有个「Zipdown」功能（下载/解压 zip 包）。解压逻辑对 zip 内的条目名没有做路径校验 → 构造恶意 zip（条目名为 `../../webshell.php` 之类）解压即可任意写文件，进一步可拿 shell。

公开题解只描述了洞的存在与原理，**未写出完整利用脚本**。

## 脚本

`exp.py`：洞 1 的批量任意文件读（按现场 IP/PORT 替换）。

## flag

> AWDU 题，flag 在靶机文件系统内，公开题解未给出具体 flag 值。

## 备注

- 出处：https://nvme0n1p.dev/posts/2025-qwb-final （「溴化锂的笔记本」）。
- 作者原话：「第一洞 … 任意读，name 必须走 POST 绕防火墙，fix 就把 POST 收掉；第二洞 Zipdown 解压可构造恶意包任意写（未写出攻击）」。
- 本题以 20.24 分位列线下赛分值榜第 5。
