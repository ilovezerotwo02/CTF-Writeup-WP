# 给岁月以文明 — ISCTF 2026 Crypto WP

> FLAG：`ISCTF{blue_shark_found_the_fault_in_the_wall}`
>
> 一键复现：`python solve.py`（依赖 `pycryptodome`、`python-flint`；本机已实测通过）

## 附件概览

| 文件 | 作用 |
| --- | --- |
| `keyring.json` | 历史密钥池，24 个 1024-bit RSA 公钥 |
| `bootstrap.json` | 用 `BS-RELAY-07` 加密（OAEP-SHA256）的 stage1 AES 密钥 |
| `manifest.json` | AES-256-GCM 加密的链路清单 |
| `stage2_keys.json` | WALL-19 / WALL-04 / WALL-23 公钥 |
| `telemetry.jsonl` | 63 条签名遥测：`digest` + `response`（签名） |
| `capsules.json` | 3 个 OAEP 胶囊：1 个真的（SEALED-19）、2 个诱饵 |
| `final_keys.json` | ARCHIVE-31 / 08 / 42 公钥 |
| `archive.json` | 用 ARCHIVE-31 包裹的 seed、salt、nonce、aad |
| `archive.bin` | `BS3B` 格式的 16 个乱序分片 |
| `blue_shark_beacon.csv` | 分片的 `signal_code → station_order` 映射 |

整条链：

```
keyring 共享素因子 → BS-RELAY-07 私钥 → bootstrap 密钥 K → manifest（指出 WALL-19 / SEALED-19 / ARCHIVE-31）
遥测 CRT 故障签名 → WALL-19 私钥 → SEALED-19 胶囊 = ARCHIVE-31 的 p 高 256 位 ‖ 低 64 位
Coppersmith 恢复中间 192 位 → ARCHIVE-31 私钥 → seed → key = SHA256(seed‖salt)
信标表重排 archive.bin 分片 → AES-GCM 解密 → flag
```

---

## Step 1：密钥池共享素因子

对所有模数（keyring + stage2 + final）两两求 gcd：

```
gcd(N[BS-RELAY-07], N[ARCHIVE-MIRROR-12]) = 512-bit 素数
```

这样就分解了 `BS-RELAY-07`，可以用 OAEP-SHA256 解开 `bootstrap.json`，得到 32 字节密钥 `K`。

## Step 2：解 manifest

`AES-256-GCM(K, nonce, aad="ISCTF|BLUE_SHARK|STAGE1")` 解出：

```json
{"operation":"BLUE_SHARK_INTERCEPT","case_ref":"BS-7/THREE-BODY/19",
 "stage2_key_ref":"WALL-19","capsule_ref":"SEALED-19","final_key_ref":"ARCHIVE-31",
 "beacon_profile":"BS-LANTERN-16",
 "message":"The Wallfacer's instruction is not in the first archive."}
```

manifest 指明了真正的链路，另外两条（WALL-04 / WALL-23、DECOY-1/2、ARCHIVE-08/42）都是诱饵。

## Step 3：签名遥测里的 RSA-CRT 故障

对每条遥测计算 `v = response^e mod n`：

- `ack` 中真实案例（ARCHIVE-DRILL-x、BS-7）的签名满足 `v == digest`，是正确签名；
- `MAINT-*` 都是噪声；
- 每个 WALL 密钥恰好有一条 `recovery` 记录是**故障签名**：CRT 只在模 p 的一半上算对了，所以

```
gcd(s^e − digest, n) = p
```

对应的是 `case=BS-7/THREE-BODY/19, node=LEGION-04, tick=1099`，由此分解 WALL-19（WALL-04、WALL-23 也能分解，但只用来解诱饵）。

## Step 4：密封胶囊 → ARCHIVE-31 的部分素因子泄露

用 WALL-19 私钥 OAEP 解 `SEALED-19`，得到 41 字节（320-bit 有效位）：

```
009a27d2856ce348ac405d5500acf3bd234f8a7110c713331cd224ceb2664a3d82e36b3846d0d2c6a9
```

这里是最难的一步。按"p 高 320 位"或"p 低 320 位"去打 Coppersmith 都失败，d / dp 低位泄露（全量爆破 k）、p⊕q、十进制高位等假设也都不对。真正的结构是：

```
leak = (p >> 256) << 64 | (p mod 2^64)        # 高 256 位 ‖ 低 64 位
p    = ph·2^256 + x·2^64 + pl,   x < 2^192 未知
```

构造首一线性多项式 `f(x) = x + (ph·2^256 + pl)·(2^64)^{-1} mod N`，用 Howgrave-Graham 格（m=t=3，X=2^192，β=0.5，满足 192 < 1023/4）求小根，LLL 用 `python-flint` 的 `fmpz_mat.lll()`：

```
p = 8073781589185276726543157400891455319300512463865591185120266505700078151617642101119868675339794560325733432886584891410043746282916341879563861905032873
```

## Step 5：seed、密钥与分片重组

1. 用 ARCHIVE-31 私钥 OAEP-SHA256 解 `rsa_seed_ciphertext`，得到 32 字节 seed：
   `6cafb194d7221ce7be87efd9e85b871c8d88e0b5be3f38bde32be0db0b876d10`
2. 档案密钥：`key = SHA256(seed ‖ salt)`，其中 salt = `ISCTF|THOUGHT-IMPRINT|V2|BLUE-SHARK`。
3. `archive.bin` 格式（坑点：4 字节 CRC 在数据**前面**，数据首字节又重复了一次序号）：

```
"BS3B" | count:u16be(=16) | { idx:u8 | len:u16be | crc32(body):u32be | body[len] } × 16
body = idx:u8 | payload
```

   所有分片的 `crc32(body)` 都校验通过，`body[0] == idx`。
4. 信标表：`signal_code` 就是分片 idx，`station_order` 是它在密文中的位置。按 station_order 排序后拼接各分片的 payload，得到 267 字节 = 密文 ‖ 16 字节 GCM tag。四个 phase（TRISOLAR-A/B/C、ECLIPSE）按 0,4,8,12 / 1,5,9,13 … 轮转交错，只是干扰信息。
5. `AES-256-GCM(key, nonce, aad="ISCTF|THREE-BODY|WALLFACER|V2")` 解密，认证通过：

```
蓝鲨安全应急小组·绝密取证记录
档案编号：BS-7/THREE-BODY/19
面壁者留下的最后一条指令已恢复。
三体舰队监听到了签名，却没有理解签名中的故障。

FLAG: ISCTF{blue_shark_found_the_fault_in_the_wall}
```

## 知识点小结

- **Batch GCD**：RSA 密钥池里重复使用的素数
- **RSA-CRT 故障攻击（Boneh–DeMillo–Lipton）**：一条错误签名就能分解 n
- **部分素因子泄露 + Coppersmith**：泄露的高位和低位不连续，未知的中间位可以化成单变量线性多项式求小根
- **文件格式逆向**：字段先后有歧义时（CRC 放在数据前还是后），用校验值来判断
