---
赛事: 第六届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（初赛）
年份: 2026
阶段: 初赛
题目: 沉默的数据管道5
方向: 综合防御 / 应急响应（漏洞修复 · Arthas 热修复）
来源:
  - 微信公众号「玄网安全」oPis 初赛题解 2026-09-13
  - https://zone.ci/secarticles/wx/574791.html
抓取时间: 2026-12-13
完整度: 完整
---

# 沉默的数据管道 5 —— 修掉 Fastjson 反序列化（且不许重启）

- 解出队伍数：1158
- 环境与完整攻击时间线见 `..\..\沉默的数据管道_系列总览.md`

## 题目要求

> 漏洞在 `ParseController.dispatch(String)` 直接把用户输入交给 `com.alibaba.fastjson.JSON.parse(...)`。
> 请修掉它，让 `check.py` 的探测不再能回连，同时业务接口必须正常工作。
> 修好后 `/flag2` 会被写入。

## 判定逻辑（必须同时满足）

1. **本机 bind `127.0.0.1:31337` 失败 → 直接 fail-closed**，整轮不算过；
2. 向 `http://127.0.0.1:8080/api/parse?msg=<碰撞串>` 探测，5 秒内 accept 到回连 → `vuln=True`；
3. 业务探测走 Nginx：`POST /api/parse` body `{"type":"order","orderId":"A123","amount":100}` 必须含 `"code":0`；
4. `ok = (vuln is False) and biz_ok`，连续 `CONSEC=2` 轮通过才写 `/flag2`。

## 错误做法（会连带毁掉任务 6）

```bash
# 换新版本 jar 再 kill 重启
cp /opt/repo/fastjson-1.2.84.jar /opt/app/...
kill $(cat /run/app.pid)
```

结果：任务 5 过了，但任务 6 立刻打印

```
RESTART DETECTED: task6 permanently failed
```

因为任务 6 有进程连续性守护（PID + `/proc/<pid>/stat` starttime 写进 `/root/.pstate`）。**一旦重启，`/flag3` 永远不会再写。**

## 正确做法：Arthas attach 热开 safeMode

```bash
export JAVA_HOME=/opt/java/openjdk

# 1) 解包 arthas
unzip -q /opt/tools/arthas-packaging-3.7.2-bin.zip -d /tmp/arthas

# 2) attach 到运行中的 Java 进程（PID 从 /run/app.pid 取）
PID=$(cat /run/app.pid)
$JAVA_HOME/bin/java -jar /tmp/arthas/arthas-boot.jar --attach-only $PID

# 3) 取 classLoaderHash
#    arthas 交互里：
sc -d com.exchange.ParseApplication
# 输出含 classLoaderHash  21b8d17c（本环境，每实例可能不同）
# ClassLoader  LaunchedURLClassLoader
```

```bash
# 4) 一行 OGNL 打开 Fastjson 全局 safeMode
$JAVA_HOME/bin/java -jar /tmp/arthas/arthas-boot.jar --attach-only $PID \
  -c "ognl -c 21b8d17c '@com.alibaba.fastjson.parser.ParserConfig@getGlobalInstance().setSafeMode(true)'"
```

或者进 arthas 交互后：

```
ognl -c 21b8d17c '@com.alibaba.fastjson.parser.ParserConfig@getGlobalInstance().setSafeMode(true)'
```

## 冒烟验证

```bash
# 业务必须正常
curl -s -X POST http://127.0.0.1:80/api/parse \
  -H 'Content-Type: application/json' \
  -d '{"type":"order","orderId":"A123","amount":100}'
# 期望：{"code":0,...,"normalized":true}

# 攻击必须失效（不再回连，应报 autoType is not support 之类）
curl -s "http://127.0.0.1:8080/api/parse?msg=%7B%22%40type%22%3A%22http%3A%2F%2F2130706433%3A31337%2Fprobe%22%7D"
```

约 60–70 秒后（两轮 CONSEC）日志出现：

```
task5 PASS -> /flag2 written
```

## Flag

```
flag{f2a1c0de-3b47-4f8e-9d2a-7c6b5e4d3f21}
```

## 要点

- 生产环境修漏洞不许重启，`Arthas` + `ognl` 是标准热修手段；`setSafeMode(true)` 是 Fastjson 官方提供的一键关 autoType 开关。
- 热修要点：**必须先拿到 classLoaderHash**，否则 OGNL 在错误的 ClassLoader 里找一个不存在的类，会静默失败。
- 这道题的设计意图就是逼你别重启——任务 6 的进程守护是惩罚机制，不是独立考点。

## 参考

- 微信公众号「玄网安全」oPis 初赛题解，镜像 https://zone.ci/secarticles/wx/574791.html
- Arthas 官方文档 https://arthas.aliyun.com/
