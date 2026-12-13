---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: EzWebSite
方向: Web安全
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# EzWebSite · 长城杯 2024 决赛

## 题面

决赛 Web 赛道。附件 `web-EzWebSite.zip`（约 24 MB）。

## 状态

`完整度: 仅题目描述` —— 附件已下载（经 `gh-proxy.com` 镜像，直连反复截断），但公开渠道**没有本题题解**。多引擎检索「EzWebSite 长城杯」「2025 CCB final EzWebSite writeup」均无结果。

## 分析方向

拿到源码后的通用审计顺序：

1. 解包后先看目录形态：若有 `package.json` → Node；`pom.xml` / `*.jar` → Java（直接 `jadx`/`cfr` 反编译 class）；`requirements.txt` → Python；`web.config` → .NET。
2. `git log` / `.git` 残留 → 从历史提交里找被删的密钥与路由。
3. 搜危险 sink：`pickle.loads`、`yaml.load`、`eval`、`os.system`、`subprocess`、`render_template_string`、`unserialize`、`readObject`、`Runtime.exec`、`ProcessBuilder`。
4. 搜模板注入点：`{{` `}}`、`${}`、`#{ }`。
5. 认证绕过：JWT（见 `Deprecated` 题的算法混淆）、session 固定、越权 IDOR、`remember_me` cookie 反序列化。

## 参考

- 附件本体：`attachments/web-EzWebSite.zip`
