# Forge / RW · Crypto（侧信道 + HNP 恢复 ECDSA/签名私钥）

> **注意**：线下赛官方未公开正式题面文本。以下为据公开题解（「溴化锂的笔记本」）还原的信息。

## 题目形态

- Real World 方向，给一个 HTTP 服务（示例 `http://10.10.10.233:5000`），提供三个接口：
  - `GET  /api/pubkey` —— 取服务端公钥
  - `POST /api/set_param` —— 设置签名参数（`kbits`、`train`、`ncount`）
  - `POST /api/train` —— 返回若干组 `(cost, sig)`
- 服务端用固定私钥对同一句固定消息反复签名，签名的随机数 `k` 位数偏小（侧信道可从耗时看出）。
- 目标：恢复私钥，伪造 token 访问 `/welcome`。

## 目标

拿 `/welcome` 的响应（其中含 flag / 判定通过信息）。

> **附件**：线下赛官方未在 GitHub 公开附件。全部赛题附件由 @雾島风起時 提供，共享于百度网盘 `https://pan.baidu.com/s/53vxptLorTbbBJHrAPchfLw`。RW 题目压缩包密码 `qwb2025_433db40863f4297994e976ae96c78344`，AWDU-fox 压缩包密码 `qwb2025_0beada07e3af90ad163525043a08a425`。
