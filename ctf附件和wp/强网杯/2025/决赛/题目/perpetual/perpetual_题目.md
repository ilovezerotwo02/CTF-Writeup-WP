# perpetual / RW · Blockchain（Solana）

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（「溴化锂的笔记本」）还原的信息。

## 题目形态

- Real World 方向，目标是一套部署在 Solana 上的 **perpetuals**（永续合约）协议实例。
- 该协议代码来自开源仓库 **solana-labs/perpetuals**（仓库现已 archive）。
- 选手需在给定 RPC / 前端入口下，构造交易把协议资金套出（原文表述为「背包套利」）。
- 现场给出了 `metrics` 端点用于观测协议状态：`http://<host>:8080/metrics`。

## 目标

利用协议实现中的缺陷，反复调用 swap，使两个 custody 的余额失衡并被套利者抽走。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。
