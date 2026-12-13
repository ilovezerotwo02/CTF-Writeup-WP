---
赛事: 强网杯（第九届）
年份: 2025
阶段: 决赛
题目: Forge
方向: Crypto
来源: https://nvme0n1p.dev/posts/2025-qwb-final, https://github.com/CTF-Archives/2025-qwbs9-final
抓取时间: 2026-12-13
完整度: 摘要
---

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

## 分析

### 1. 侧信道：用耗时筛出「k 偏小」的样本

`/api/train` 每次返回一批 `(cost, sig)`。`cost` 反映了这次签名里 `k` 的位长 —— `k` 越小，标量乘越快。按耗时升序排序，取**最快的前 60 个**，这批样本的 `k` 大概率落在 `kbits=240` 附近而不是完整位长。

参数设置：

```json
{"kbits": 240, "train": 100, "ncount": 400}
```

被签名的消息固定：

```python
msg = b"Not your keys, not your coins!"
```

### 2. 归约为 HNP（Hidden Number Problem）

设第 i 次签名的随机数为 `k_i`，时间戳 `t_i`（秒）与微秒 `u_i`，则

```
k_i = t_i + u_i * d   (mod n)
```

其中 `d` 是私钥，`n` 是曲线阶。对多组样本作差消元，可写成

```
k_i = w_i * k_1 + l_i * n + c_i
```

把 `k_i` 看作小量（`< 2^kbits`），以 `bias = 2^(kbits-1)` 做中心化，构造格后 LLL 归约，逐个候选验证

```python
kj_calc = (current_ts[j] + current_us[j] * d) % n
assert kj_calc < 2 ** kbits
```

命中即得到私钥，写入 `privkey.txt`。

### 3. 伪造 token

拿到 `d` 后，用 `sha256(payload_b64)` 签名，拼成 `{payload_b64}.{sig_b64}` 作为 token 访问 `/welcome`。

## 脚本

- `exp.py`：拉 `/api/pubkey`、设参数、拉 `/api/train`、按耗时筛样本、落盘 `sigs.json`
- `solve.sage`：HNP 格 + LLL + 逐组验证得私钥，再签 token 访问 `/welcome`

## flag

> Real World 题，判定为访问 `/welcome` 成功，无 CTF flag。

## 备注

- 出处：https://nvme0n1p.dev/posts/2025-qwb-final （「溴化锂的笔记本」）。
- 作者原话：「队友用 AI 切，主要操作是做调用然后侧信道」。
- 本题线下赛未进入分值榜前 5。
