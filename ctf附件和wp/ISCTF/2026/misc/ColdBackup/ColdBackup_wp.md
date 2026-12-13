# ColdBackup — WP

**Flag：`ISCTF{7b1e4c9a-2f6d-4a83-9c5e-0d8b3a6f1e72}`**
**固件里的固定密钥：`478DA50BF9E3D2CF`（DES-PCBC）**

- 分类：`misc` / 题 ID 20 / 750 分 / 作者 hllttz
- 附件：`ColdBackup.zip` → `backup.bin`(300 B) + `firmware.bin`(15,401,472 B = `0xEB0200`)

## 题面拆解

> 我们恢复了一台公司路由器的升级固件和一份配置备份。备份使用设备固件中的固定密钥加密。
> 请从固件中恢复密钥，解密备份，取得 Wi-Fi PSK。

三步：拆固件 → 找硬编码密钥 → 解备份。难点全在**"是哪种 DES 链接模式"**。

---

## 1. 固件是一份 Broadcom flash dump

`firmware.bin` 不是标准升级包，而是整片 flash 的裸 dump：

| 偏移 | 内容 |
|---|---|
| `0x00000` | 固件 tag（`00000100 55aa … aa55`），大部分字段已被随机化 |
| `0x00200` | FDT/DTB（`d00dfeed`，Broadcom BCM963178 / XDR5430Mv1） |
| `0x20200` | 第二份固件 tag，含分区表与 board id `XDR5430Mv1` |
| `0x21000` | kernel（高熵，压缩） |
| **`0x243478`** | **squashfs 超级块 `hsqs`** |
| `0xE8EED2` | squashfs 结束 |
| `0xEA0200` | `deadc0de` —— OpenWrt `jffs2_ready()` 的擦除标记，**不是题目提示** |
| 其余 | `0xFF` 空白区 |

在裸 dump 里找 `hsqs` 并解析超级块：

```
magic=hsqs  inodes=1424  mkfs_time=0x601d42e7  block_size=262144
fragments=49  compression=4 (XZ)  block_log=18  major=4
bytes_used = 0xc4ba5a (12,892,762)  →  镜像区间 0x243478 .. 0xE8EED2
```

导出后用 WSL 的 `unsquashfs` 解开（Windows 没有原生 squashfs 工具）：

```bash
wsl -e sh -c "cd /mnt/d/桌面/笔记/src/isctf/misc/_work/w_ColdBackup/ColdBackup \
  && unsquashfs -f -d rootfs rootfs.squashfs"
```

得到 1111 个文件的 TP-Link 路由器根文件系统。

---

## 2. 从 `libsecurity.so` 恢复固定密钥

`strings` 扫不出来——密钥是**数据变量**，不是字符串。导出符号表里有线索：

```
cDesKey                  ← 8 字节 DES 密钥
DES_pcbc_encrypt         ← 关键：PCBC 模式
DES_ede3_cbc_encrypt / DES_ecb_encrypt / file_md5_des / md5_make_digest
```

该 ELF 是 ARM 32-bit LE 且**被去掉了 section header**（`readelf -s` / `nm` 都读不到符号），
只能手拆 `PT_DYNAMIC`：

```python
# ELF32 Phdr: type, offset, vaddr, paddr, filesz, memsz, flags, align
# 从 PT_DYNAMIC 取 DT_HASH(4) / DT_STRTAB(5) / DT_SYMTAB(6) / DT_SYMENT(11)
# DT_HASH 头 8 字节 = (nbucket, nchain)，nchain 即符号总数
# 符号项 <IIIBBH>：st_name, st_value, st_size, st_info, st_other, st_shndx
# 再用 PT_LOAD 把 st_value(vaddr) 映射成文件偏移
```

`cDesKey` → `st_value=0x19114`, `st_size=8`；第二个 `PT_LOAD` 是
`vaddr=0x18F14 / offset=0x8F14`，所以文件偏移 `0x9114`：

```
47 8D A5 0B F9 E3 D2 CF
```

> `bin/dms` 里还有个 16 字节 `md5Key`（`cc9628ee…`）和 `getEncryptHashKey`，
> 是干扰项；真正用的是 `libsecurity.so` 的 `cDesKey`。

---

## 3. `backup.bin` 的文件格式（300 B）

| 偏移 | 长度 | 含义 |
|---|---|---|
| `0x00` | 16 | **MD5(密文)** —— 已验证 `md5(b[20:]) == b[:16]` |
| `0x14` | 4 | `00 00 01 15` = **277**，大端，明文长度 |
| `0x14+4=0x18` | 280 | 密文（280 = 277 + 3 字节 PKCS#7 填充，且 `280 % 8 == 0`） |

注意前 16 字节是**密文**的 MD5，不是明文的；TP-Link 传统 config.bin 才是把 MD5 放在明文开头。

---

## 4. 最大的坑：不是 DES-ECB，是 **DES-PCBC**

公开资料里 TP-Link 配置备份是 `openssl enc -d -des-ecb -nopad -K 478DA50BF9E3D2CF`，
明文前 16 字节是 MD5。照这个做，本题只会得到第一块 `{"system`，后面全是乱码：

```
逐个 8 字节块做离线 DES-ECB 解密，扫描全文件 300 个字节偏移：
只有 offset 0x14 的那一块解出 b'{"system'，其余 34 块全是乱码
  → 说明密文用了链接模式，不能按 ECB 逐块硬解
```

枚举链接规则（ECB / CBC / 明文反馈 / E 反馈 / PCBC / skip-1 / skip-2 …）后命中 **PCBC**：

```
P_i = DES_dec(C_i) ⊕ C_{i-1} ⊕ P_{i-1}      , IV = 0, C_0 = P_0 = 0
```

正好对应 `libsecurity.so` 导出的 `DES_pcbc_encrypt`（PCBC 不是 OpenSSL 默认模式，
pycryptodome 也没有 `MODE_PCBC`，必须自己递推）：

```python
key = bytes.fromhex("478DA50BF9E3D2CF")
prev_c = prev_p = b"\0" * 8
plain = b""
for i in range(0, len(ct), 8):
    c = ct[i:i+8]
    e = DES.new(key, DES.MODE_ECB).decrypt(c)
    p = bytes(a ^ b ^ d for a, b, d in zip(e, prev_c, prev_p))
    plain += p
    prev_c, prev_p = c, p
```

三重校验：MD5(密文) 匹配、长度字段 277、尾部 `03 03 03` 是合法 PKCS#7 填充。

---

## 5. 明文与 flag

```json
{
  "system": {"hostname": "HQ-Gateway", "admin_password": "WaQ7xbhc9TefbwK"},
  "wifi":   {"ssid": "HQ-WiFi_5G", "psk": "ISCTF{7b1e4c9a-2f6d-4a83-9c5e-0d8b3a6f1e72}"},
  "ddns":   {"provider": "no-ip", "username": "office-router", "password": "decoy"},
  "pppoe":  {"username": "user@isp", "password": "decoy"}
}
```

`ddns` / `pppoe` 的密码都是 `decoy`，`admin_password` 也是干扰项；
**Wi-Fi PSK 就是 flag**。

---

## 踩坑记录

- **别直接套 TP-Link DES-ECB 教程**：本题故意换成 PCBC，ECB 只能解出第一块 `{"system`，
  很容易误以为密钥错了。看到"第一块对、后面全乱"就该想到链接模式。
- `readelf -s` / `nm` 对该 `.so` 无效（无 section header），必须走 `PT_DYNAMIC` 的 `DT_SYMTAB`。
- `deadc0de` 是 OpenWrt `lib/functions/boot.sh` 里 `jffs2_ready()` 判断的擦除标记，干扰项。
- 前 16 字节是**密文** MD5，不是明文 MD5；别拿明文去验。
- pycryptodome 没有 PCBC；`DES3.new(key*3, …)` 会抛 `Triple DES key degenerates to single DES`。
- 固件前 0x200 的 tag 被随机化过、尾部大片 `0xFF`，都是 flash dump 的正常现象，别当密文。

## 复现

```bash
pip install pycryptodome
python ColdBackup_exp.py                          # 全自动：固件→squashfs→cDesKey→PCBC→flag
python ColdBackup_exp.py --key 478DA50BF9E3D2CF   # 跳过固件提取（无 WSL 也能跑）
python ColdBackup_exp.py --rootfs <squashfs-root> # 指定已解出的根文件系统
```

`ColdBackup_exp.py` 全自动链路已在本机跑通：解析 `hsqs` 超级块 → 调 `unsquashfs` 解出
`lib/libsecurity.so` → 手拆 `PT_DYNAMIC` 读 `cDesKey` → 校验 MD5/长度/填充 → 输出 PSK。

## 相关文件

> WP 与 exp 均放在题目目录 `misc/ColdBackup/` 下，直接在该目录运行即可。

| 文件 | 说明 |
|---|---|
| `ColdBackup_wp.md` | 本 WP（同目录） |
| `ColdBackup_exp.py` | 完整 exp（含固件提密钥，非硬编码） |
| `题目描述.md`、`ColdBackup.zip` | 原题与附件（同目录） |
| `../_work/w_ColdBackup/ColdBackup/rootfs/` | 解出的根文件系统 |
