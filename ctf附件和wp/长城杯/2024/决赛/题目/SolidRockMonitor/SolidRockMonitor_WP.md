---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 决赛
题目: SolidRockMonitor
方向: Web安全
来源: https://github.com/CTF-Archives/2025-ccb-final
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# SolidRockMonitor · 长城杯 2024 决赛

## 题面

决赛 Web 赛道。附件 `web-SolidRockMonitor.zip`（19,363,186 B）内为单个文件：

```
web-SolidRockMonitor.zip
└── SolidRockMonitor-0.0.1-SNAPSHOT.jar   # Spring Boot fat jar
```

## 分析方向

Spring Boot fat jar 的审计路径：

1. `jar tf SolidRockMonitor-0.0.1-SNAPSHOT.jar | head` 看结构；`BOOT-INF/classes/` 是业务代码，`BOOT-INF/lib/` 是依赖。
2. 解出 `BOOT-INF/classes/`，用 `jadx` 或 CFR 反编译全部 `.class`。
3. 看 `application.properties` / `application.yml` 里有没有写死的密钥、数据库口令、`management.endpoints.web.exposure.include=*`（Actuator 全开）。
4. Spring 常见考点：
   - **Actuator 未授权**：`/actuator/env`、`/actuator/heapdump`（heapdump 里有明文口令与 session）。
   - **SpEL 注入**：`@Value("#{...}")`、`SpelExpressionParser.parseExpression` 的参数可控。
   - **模板注入**：Thymeleaf 的 `__${...}__` 预处理表达式。
   - **反序列化**：`ObjectInputStream.readObject`、`XStream`、`Jackson` 的 `enableDefaultTyping`。
   - **Log4j2 / Fastjson** 版本漏洞：先看 `BOOT-INF/lib/` 里 jar 的版本号。
5. 附件名 `SolidRockMonitor`（磐石监控）暗示是**监控系统**，端点可能有 `/monitor`、`/metrics` 之类。

## 状态

`完整度: 仅题目描述` —— 附件真实（19,363,186 B，1 entry，`testzip()` 通过），公开渠道无本题题解。

## 参考

- 附件本体：`attachments/web-SolidRockMonitor.zip`
