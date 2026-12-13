---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: Qcalc
方向: Misc
来源: https://blog.wm-team.cn/index.php/archives/87/
抓取时间: 2026-12-13
完整度: 摘要
---

# Qcalc / Misc

## 题面
Android 漏洞利用题：需要写一个利用 apk，提交到 POC Tester 跑，flag 在靶机 `/data/data/com.qinquang.calc/flag-xxxxxxxx.txt`。

## 分析（来自 W&M 战队 WP）

W&M 的做法：用 jadx 打开 `challenge.apk` 并存成 gradle 工程，然后在 VS Code 里用 Copilot + GPT 辅助读代码。整条链是**三个 Activity 接力 + 一次 YAML 反序列化**：

### 1. MainActivity：deeplink 注入 Intent
- `MainActivity` 接收 `qiangcalc://` 的 deeplink；
- 如果传入的 expression 里含 `intent:` 字样，就把构造好的 Intent 存到 `getIntent()` 上（而不是立刻启动）；
- 计算过程抛异常时，把这段保存的 Intent 交给 `BridgeActivity`。

### 2. BridgeActivity：token 校验后转交权限
- 校验一个**固定的 sha-256 token**；
- 校验通过后 `startActivity`，并把 `history.yml` 的读写权限（FileProvider grant）授给传入的 Intent 目标。

### 3. HistoryActivity：SnakeYAML 反序列化 → 命令执行
- `HistoryActivity` 用 **SnakeYAML** 加载 `history.yml`；
- 工程里存在 `PingUtil` 类，其 setter/getter 可触发命令执行，构成 YAML 反序列化 gadget。

### 4. 串起来
1. 用 deeplink 让 `BridgeActivity` 打开**自己写的 Activity**（借它的 token 校验与 grant 逻辑）；
2. 往 `history.yml` 写入构造好的反序列化 YAML（`!!com.qinquang.calc.PingUtil` 之类，把命令设为 `cat /data/data/com.qinquang.calc/flag-*.txt`）；
3. 再让 `BridgeActivity` 打开 `HistoryActivity`，触发加载 → 命令执行 → 回显 flag。

## 备注
- W&M 的 WP 中本题**只有截图、没有可复制的脚本**，因此本文记录的是分析链与利用顺序，不是可直接运行的 exp。
- 公开题解未检索到其他队伍的完整 exp / POC apk；靶场 `qwb2025.0e7.cn:500x` 已下线，无法复现。
