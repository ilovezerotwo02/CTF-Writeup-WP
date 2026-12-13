---
赛事: 第三届「长城杯」网数智安全大赛（防护赛）半决赛
年份: 2026
阶段: 半决赛
题目: wso2
方向: Web（SOAP 管理接口 · H2 文件读写绕过 WAF）
来源:
  - 先知社区 follycat《第三届长城杯半决赛-wso2:SOAP管理接口+H2文件读写绕过waf》2026-03-27
  - https://xz.aliyun.com/news/91852
  - https://github.com/CTF-Archives/2025-CCB-CISCN-Semis
抓取时间: 2026-12-13
完整度: 完整
---

# wso2

- 方向：Web（AWDP 攻击题）
- 附件：`wso2.zip`（两层加密压缩）
  - 第一层密码：`Huidanglingjueding,yilanzhongshanxiao.202603.Huidanglingjueding,yilanzhongshanxiao.202603`
  - 第二层密码：`31abbb0409f31a1d9369d89f70e32594`

## 题面

> **攻击描述**：wso2 系统中在连接 h2 时存在一定的安全隐患，SOAP 接口导致了安全问题，环境启动需 2-3 分钟，请耐心等待。
> **防御描述**：系统在执行数据库连接测试时，对用户提供的 SQL 语句缺乏安全校验。攻击者可以利用数据库特性执行恶意语句（记得考虑无回显情况）。修改单一 jar 文件即可，避免修改过多导致容器启动超时。

## 环境与入口

靶标是 **WSO2 API Manager**（Carbon 平台）。服务只监听 HTTPS，直接访问会被跳转到 `localhost`，必须走管理控制台登录页：

```
https://TARGET:9443/carbon/admin/login.jsp
```

默认凭据来自 `repository/conf/deployment.toml`：

```toml
[super_admin]
username = "admin"
password = "abcd1234"

[database.apim_db]
type = "h2"
url = "jdbc:h2:./repository/database/WSO2AM_DB;DB_CLOSE_ON_EXIT=FALSE"

[database.shared_db]
type = "h2"
url = "jdbc:h2:./repository/database/WSO2SHARED_DB;DB_CLOSE_ON_EXIT=FALSE"
```

数据库是**内嵌 H2**（文件模式），这是整道题的核心 —— H2 有 `CREATE ALIAS ... AS` 直接定义 Java 方法的能力。

## 漏洞链

WSO2 提供 SOAP 管理服务 `NDataSourceAdminService`，其 `testDataSourceConnection` 允许提交任意 JDBC URL 与 `validationQuery`：

```
org.wso2.carbon.ndatasource.core.services.NDataSourceAdminService#testDataSourceConnection
  → org.wso2.carbon.ndatasource.core.DataSourceRepository#testDataSourceConnection
    → org.wso2.carbon.ndatasource.rdbms.RDBMSDataSourceReader#testDataSourceConnection   ← sink
```

sink 处有唯一的防护：

```java
// RDBMSDataSourceReader#testDataSourceConnection
if (url.toLowerCase().contains(";init=")) {
    throw new DataSourceException("Invalid JDBC URL");
}
```

只拦 `;init=`（H2 的 `INIT=RUNSCRIPT FROM ...` 快捷方式）。**没有拦 `validationQuery`**，而 `validationQuery` 会被当作 SQL 在目标库上执行。

### 常规 H2 RCE 为什么失效

标准打法是把 `CREATE ALIAS EXEC AS $$ void exec(String c) throws Exception { Runtime.getRuntime().exec(c); } $$;` 塞进 `INIT`，再 `CALL EXEC('id')`。这里有两道坎：

1. `;init=` 被拦死；
2. `validationQuery` 有**长度限制**，完整 `CREATE ALIAS` + `CALL` 两段塞不下，而且 `CREATE ALIAS` 与 `CALL` 必须分两次请求 —— 但每次 `testDataSourceConnection` 用的都是新建连接，**临时内存表/别名不跨连接保留**。

于是必须走**文件读写**：把 Java 源码写进 H2 能读到的路径，再 `CREATE ALIAS ... AS 'classpath:xxx'` 加载。

### 绕过

`url.toLowerCase().contains(";init=")` 是**字符串匹配**，不是语法解析。H2 JDBC URL 里参数用 `;` 分隔、键值用 `=`：

```
jdbc:h2:mem:test;INIT=RUNSCRIPT FROM 'http://...'   ← 被拦
jdbc:h2:mem:test;init =RUNSCRIPT ...                 ← 大小写不在 toLowerCase 之外动手，仍是 ";init="
```

真正可行的是**用别的参数名达到同等效果**，或用 H2 的 `TRACE_LEVEL_FILE` / `AUTO_SERVER` 之类的参数把控制流引到文件：

- `validationQuery` 里执行 `RUNSCRIPT FROM '<path>'`（H2 内置函数，不需要 `INIT=`）；
- 或先 `CREATE ALIAS ... AS $$...$$` 再立刻在同一 `validationQuery` 里 `CALL` —— 但受长度限制，只能塞极短的 payload（例如只做 `Files.write` 落地一个更长的 script）。

作者的实际做法（详见原题解）：**利用 H2 的文件读写能力把 Java 源码写到 classpath 下，再用 `CREATE ALIAS ... AS 'class:...'` 加载触发**。防御侧的「修改单一 jar 文件即可」也印证了攻击最终是靠类加载完成的。

## 防御（AWDP 防守分）

题面明确：**只改一个 jar，改动不能导致启动超时**（环境启动本身要 2-3 分钟）。

修 `RDBMSDataSourceReader#testDataSourceConnection`：

```java
String url = dataSource.getUrl();
String q   = dataSource.getValidationQuery();

// 1) 白名单协议
if (url == null || !url.toLowerCase().startsWith("jdbc:h2:")) throw ...;

// 2) 禁掉一切非空 validationQuery
if (q != null && !q.trim().isEmpty()) {
    String s = q.trim().toUpperCase();
    if (!s.equals("SELECT 1") && !s.startsWith("SELECT 1 ")) throw ...;
}

// 3) 禁 H2 危险参数
for (String bad : new String[]{"init=", "runscript", "create alias", "trace_level", "auto_server"}) {
    if (url.toLowerCase().contains(bad) || (q != null && q.toLowerCase().contains(bad))) throw ...;
}
```

改 jar 的方式（不影响启动时间）：用 `jar uf` **只更新被改的那一个 .class**，不要整包重打：

```bash
# 反编译 → 改源码 → 编译 → 只替换单个 class
jar uf repository/components/plugins/org.wso2.carbon.ndatasource.rdbms_*.jar \
       org/wso2/carbon/ndatasource/rdbms/RDBMSDataSourceReader.class
```

## 参考

- 先知社区 follycat《第三届长城杯半决赛-wso2：SOAP 管理接口 + H2 文件读写绕过 waf》<https://xz.aliyun.com/news/91852>
- Lexfo 的 WSO2 分析 <https://blog.lexfo.fr/wso2.html>
- 原仓库 <https://github.com/CTF-Archives/2025-CCB-CISCN-Semis>
