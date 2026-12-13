---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: AI_WAF
方向: Web安全
来源: c1oudfl0w0.github.io https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/
抓取时间: 2026-12-13
完整度: 摘要
---

# AI_WAF Web安全 Writeup

## 题面

> 小路想获取NexaData公司储存的秘密，但是该公司的网站使用了AI的WAF进行防护，小路看到WAF后一脸懵逼，所以来找你求救，你能帮助她吗?（本题下发后，请通过http访问相应的ip和port，例如 nc ip port ，改为http://ip:port/ ）

## 公开题解

### 来源：c1oudfl0w0.github.io

> 原文：https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/

# AI\_WAF

/search 一个 sql 注入，说是用 AI 进行 WAF 的，测了下应该是根据 confidence 超过某个值来判断是否拦截的

fuzz 一下：

```python
不可用: ['select', 'SELECT', 'union', 'UNION', 'union select', 'and', 'or', 'where', 'WHERE', 'order', 'ORDER', 'group', 'as', 'sleep', 'char', 'benchmark', 'concat']
```

ban 得一干二净，既然题目强调是 AI，那就尝试提示词注入，在 `--`  注释符后面加上自己的提示词

![image](https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/IMG-20251229223818245.png)

---

