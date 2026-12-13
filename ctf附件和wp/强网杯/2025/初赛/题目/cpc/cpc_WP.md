---
赛事: 强网杯（第九届）
年份: 2025
阶段: 初赛
题目: cpc
方向: Misc
来源: https://blog.wm-team.cn/index.php/archives/87/
抓取时间: 2026-12-13
完整度: 完整
---

# cpc / Misc

## 题面
> https://47.104.146.31:9443/sslvpn。
> flag是checkpoint存储的一个口令，禁止爆破，请将最终得到的正确口令放入 'flag{ }' 中提交。镜像链接: https://pan.baidu.com/s/1o6QpI4zNV2XlLeUqUlABzg 提取码: teyd

给一台 Check Point SSL VPN 与一份镜像，要求拿到 Check Point 里存储的某个口令（不许爆破）。

## 分析（W&M）

### 1. 手上有的是审计日志
附件里的日志是 Check Point **SmartConsole 审计日志**，大量 `FieldsChanges`、`Portals[...]` 记录。翻日志可以抓到关键线索：

```
@PKI Sign Key: 'b0c7dd819e9d8e7e47729087'
InternalPort '8881','8882','444','8991','8082'
IpAddress '192.168.1.157'
（域账号）qwb1
```

### 2. 本地搭同版本环境，grep 出对象库
按镜像版本在本地起一台同版本 Check Point（R81.20），然后：

```bash
grep -r qwb1 /var/opt/CPsuite-R81.20/fw1/
```

命中 `/var/opt/CPsuite-R81.20/fw1/database/servers_objects.C`，其中：

```
:login_password (5d5b4d42424e3e292e174a3c315c4d18793c2142657223174a2062601a3c23275625433375391939702b41)
:username (qwb1)
```

### 3. 认出密文格式
这串十六进制是 Check Point 的 `obscure_au_pw` 格式（实现在 `objlib.dll`），密钥串为：

```
ModifiedFwPropertySheetWithOKTheSheetIDS_LDAP_AU_PROPERTIESNULL0FW_WP_OBJECTS
```

公开参考实现：<https://gist.github.com/rxwx/47cab53bb867e4b631685af62db335e8>。

### 4. 解密
W&M 给出的完整实现要点：
- hex 解码后**反转字节序**；
- 校验尾部 `11TRAC`；
- 逐字节 `chr(x ^ (KEY_STR[i % len(KEY_STR)] - 0x20))`。

```python
KEY_STR = "ModifiedFwPropertySheetWithOKTheSheetIDS_LDAP_AU_PROPERTIESNULL0FW_WP_OBJECTS"

def get_byte(ct, i):
    return ct[i]

def inner_decode(ct):
    return bytes(reversed(bytes.fromhex(ct.decode() if isinstance(ct, bytes) else ct)))

def decode(hexstr):
    raw = bytes.fromhex(hexstr)
    raw = raw[::-1]                       # 反转字节序
    assert raw[-6:] == b"11TRAC", raw[-6:]
    raw = raw[:-6]
    return raw

def decrypt(hexstr):
    raw = decode(hexstr)
    return "".join(chr(b ^ ((ord(KEY_STR[i % len(KEY_STR)]) - 0x20) & 0xff))
                   for i, b in enumerate(raw))

if __name__ == "__main__":
    print(decrypt("5d5b4d42424e3e292e174a3c315c4d18793c2142657223174a2062601a3c23275625433375391939702b41"))
```

跑出来的明文就是要提交的口令，套 `flag{}` 提交。

## 脚本
`cp_obscure_pw.py`（W&M 算法的可运行版本）。

## flag
公开题解未给出最终口令明文（W&M 只贴了算法与密文）。按题意格式为 `flag{<解出的口令>}`。

## 备注
- 本题不在 CTF-Archives 的 GitHub Release 附件里，镜像走百度网盘（提取码 `teyd`），本机未下载。
- 相关 gist 与 `objlib.dll` 的 `obscure_au_pw` 实现是解题核心，Check Point 官方无公开文档。
