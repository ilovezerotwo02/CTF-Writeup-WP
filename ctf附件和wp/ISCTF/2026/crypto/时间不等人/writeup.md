# ISCTF 2026 — Crypto「时间不等人」Writeup

## Flag

```
ISCTF{T1m3_1s_Th3_0nly_S3cr3t_2026}
```

## 分析

`encrypt.py`：

```python
random.seed(int(time.time()))
key = bytes(random.getrandbits(8) for _ in range(len(flag)))
ct  = bytes(a ^ b for a, b in zip(flag, key))
```

- 种子是**秒级 Unix 时间戳**，题目给出运行时间「北京时间 2026-11-12 20:26」，只差秒数，搜索空间 60 个。
- 注意时区：北京时间 = UTC+8，换算成时间戳时要带上 `+08:00`，否则会偏 8 小时。
- 已知明文头 `ISCTF{` 用来判定正确的种子。

## 解题脚本

```python
import random, datetime
ct = bytes.fromhex("ce888681cf60d92e4d07406954fa198ce446371f4d316399ff1a4c008533ecb25df259")
tz = datetime.timezone(datetime.timedelta(hours=8))
t0 = int(datetime.datetime(2026, 11, 12, 20, 26, tzinfo=tz).timestamp())
for t in range(t0 - 3600, t0 + 3600):          # 放宽到 ±1 小时，防止题面时间不准
    random.seed(t)
    key = bytes(random.getrandbits(8) for _ in ct)
    pt = bytes(a ^ b for a, b in zip(ct, key))
    if pt.startswith(b"ISCTF{"):
        print(t, pt)
```

输出：

```
1794486397 b'ISCTF{T1m3_1s_Th3_0nly_S3cr3t_2026}'
```

种子 `1794486397` = 2026-11-12 20:26:37（UTC+8），落在题面给的那一分钟内。

## 要点

`random`（MT19937）不是密码学 PRNG，用时间戳做种子等于把密钥空间压到「可能的运行时刻数」。
