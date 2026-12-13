---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: 沉默的数据管道1
方向: 综合防御 / 应急响应（日志分析 · 首次入侵时间）
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
抓取时间: 2026-12-13
完整度: 完整
---

# 沉默的数据管道 1 —— 首次成功入侵的时间与来源

- 解出队伍数：1350（系列中最容易的一题）
- 环境与完整攻击时间线见 `..\..\沉默的数据管道_系列总览.md`

## 题目要求

> 找到攻击者**第一次成功利用漏洞**的时间与来源 IP，格式：
> `flag{[来源IP]_[YYYYMMDD-HHMMSS]}`

## 分析过程

日志在 `/var/log/nginx/access.log`，时间是 `+0800`。

```bash
# 1) 先看有哪些异常源 IP
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -rn | head

# 2) 筛出返回 200 的 /api/parse 请求（只有成功利用才会 200）
grep '/api/parse' /var/log/nginx/access.log | awk '$9 == 200'

# 3) 按时间排序取第一条
grep '/api/parse' /var/log/nginx/access.log | awk '$9 == 200' | sort -k4 | head -3
```

关键点：

- 前面 03:37–03:41:55 那批 `sqlmap/1.7.11` 请求全部是 404 或 4xx，**不是**成功入侵。
- 03:45–03:50 的 `Inet4Address` / `JndiConverter` / `JdbcRowSetImpl` 变体也全是 4xx/5xx，**不是**。
- **第一条 200 的 `/api/parse` 是 03:42:17**，源 IP `203.0.113.7`，payload 里 `http://3405803783:31337/probe`（`3405803783` = `203.0.113.7` 的十进制，故意绕过关键词匹配）。

等价提取命令：

```bash
grep '/api/parse' /var/log/nginx/access.log \
  | awk '$9==200 {print $1, $4, $7}' \
  | sort -k2 | head -1
```

## Flag

```
flag{203.0.113.7_20260812-034217}
```

## 要点

日志题最常错的两种：把**扫描**当成入侵成功（要筛状态码 200）、把 03:51:15 那次重复确认当成首次（要按时间排序取第一条）。另外注意日志时区是 `+0800`，与 `check.py` 内部 UTC 时间的换算。

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
