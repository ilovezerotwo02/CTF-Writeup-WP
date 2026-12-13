---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: 沉默的数据管道3
方向: 综合防御 / 应急响应（内存马排查 · 路由取证）
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
抓取时间: 2026-12-13
完整度: 完整
---

# 沉默的数据管道 3 —— 后门路由

- 解出队伍数：1284
- 环境与完整攻击时间线见 `..\..\沉默的数据管道_系列总览.md`

## 题目要求

> 攻击者植入了内存马，新增了一条原始系统中不存在的路由。给出该路由路径，格式：
> `flag{<完整路由路径>}`

## 三重证据

### 证据一：访问日志的分布差异

```bash
grep -c '/api/v2/health' /var/log/nginx/access.log
```

03:41:55 之前该路径全是 404（攻击者在盲猜）；04:17:57 之后开始出现 200。说明这个路径**在 04:03 注入之后才存在**。

### 证据二：原始路由表里没有

从 fat jar 里还原 Spring 的 Controller 映射：

```bash
cd /tmp && mkdir app && cd app
unzip -q /opt/app/exchange-platform.jar
grep -rl 'RequestMapping\|GetMapping\|PostMapping' BOOT-INF/classes | head
javap -p -c BOOT-INF/classes/com/exchange/*.class 2>/dev/null | grep -o '"/[a-zA-Z0-9/_-]*"'
```

原始路由只有：`/api/parse`、`/api/status`、`/api/heartbeat`、`/api/report/summary`、`/api/order/query`、`/api/config/list`、`/admin/login`、`/admin/notices`。

**`/api/v2/*` 整个命名空间都不存在。**

### 证据三：Arthas 抓到内存里的注册

```bash
export JAVA_HOME=/opt/java/openjdk
unzip -q /opt/tools/arthas-packaging-3.7.2-bin.zip -d /tmp/arthas
$JAVA_HOME/bin/java -jar /tmp/arthas/arthas-boot.jar --attach-only $(cat /run/app.pid)

# 在 arthas 交互里：
sc com.ms.*
# com.ms.shell.HealthShell
# com.ms.agent.Cfg
# com.ms.agent.Boot
# com.ms.shell.MetricFilter
```

反编译 `HealthShell` / `Boot` / `Cfg` 可直接看到路径常量：

```
ognl -c <classLoaderHash> '@com.ms.agent.Cfg@ROUTER'
# "/api/v2/health"
```

`Boot.injectController` 通过 `RequestMappingHandlerMapping.registerMapping` 动态注册，所以磁盘上的 jar 里查不到、只有运行时内存里有。

## 验证后门可执行

```bash
curl -s "http://127.0.0.1:8080/api/v2/health?metrics=$(echo -n id | base64)"
# 回显里带 uid=0(root) ...  => 确认是命令执行马
```

## Flag

```
flag{/api/v2/health}
```

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
