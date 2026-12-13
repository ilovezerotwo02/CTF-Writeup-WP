---
赛事: 长城杯
届次: 第二届（暨第十八届 CISCN 创新实践能力赛）
年份: 2024
阶段: 初赛
题目: server
方向: PWN
来源: https://github.com/CTF-Archives/2024-CCB-CISCN-Quals、附件 server.tar.gz
抓取时间: 2026-12-13
完整度: 仅题目描述
---

# server · 长城杯 2024 初赛

## 题面

> Make good use of the todo server.
>
> （本题下发后，请通过 http 访问相应的 ip 和 port，例如 `nc ip port` 改为 `http://ip:port/` ，主页是空白页）

解出 **0** 队 / 分值 500。附件 `server.tar.gz`（1,306,362 B）已落盘。全场零解出之一。

## 分析方向

题面明确是**通过 HTTP 访问的 todo server**，主页空白。通行路径：

1. 解压 `server.tar.gz`，看是源码（Node/Python/Go/Java）还是二进制 + 配置。
2. 若为源码：`grep` 路由定义，找隐藏 API（`/todo` `/admin` `/debug` `/backup`），看鉴权逻辑与参数处理。
3. 若为二进制：`checksec` + IDA 找 HTTP 请求处理函数（常调 `sscanf` / `strtok` 解析请求行与 header）。
4. **零解出**说明题目难度极高，常见原因：
   - 需要多阶段利用链（信息泄露 → 鉴权绕过 → RCE）
   - 有非标准协议细节（HTTP 请求走私、分块编码、header 大小写/重复绕过）
   - 依赖特定环境（题目给了 `Dockerfile` 要本地复现再打远程）
5. "Make good use of the todo server" 提示重点在**todo 功能本身** —— 任务项的增删改查里可能有反序列化、SQL 注入或命令注入点。

## 状态

`完整度: 仅题目描述` —— 官方题面明确，附件已落盘，但**全场零解出、全网无题解**。不臆造利用链与 flag。
