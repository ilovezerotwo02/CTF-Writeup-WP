# ISCTF 2026 — Crypto「小蓝鲨的值班表」Writeup

## Flag

```
ISCTF{one_record_per_byte_never_hides_a_thing}
```

## 附件

| 文件 | 内容 |
|---|---|
| `blueshark_selfcheck.txt` | 95 行，`20` ~ `7e`，即全部可打印 ASCII |
| `blueshark_selfcheck.enc` | 95 行，每行 32 位 hex（16 字节） |
| `blueshark_notice.enc` | 214 行，每行 32 位 hex |

## 分析

导出格式是「**每个字节一条记录**」，每条记录单独加密成一个 16 字节块。分组加密（类似 ECB）对同一明文字节永远输出同一个块。

自检文件正好是 0x20–0x7e 每个字符各加密一次，等于把**整本密码本**交了出来：`selfcheck.enc` 第 i 行就是字符 `selfcheck.txt` 第 i 行的密文。

`selfcheck.enc` 的 95 个块互不相同，直接建字典查表即可，不需要知道密钥和算法。

## 解题脚本

```python
plain  = open("blueshark_selfcheck.txt").read().split()
cipher = open("blueshark_selfcheck.enc").read().split()
notice = open("blueshark_notice.enc").read().split()

book = {c: chr(int(p, 16)) for p, c in zip(plain, cipher)}
print("".join(book[x] for x in notice))
```

输出：

```
BLUESHARK OPS NOTICE HOUTING NIGHT DESK FROM LITTLE BLUE SHARK MAINTENANCE WINDOW CONFIRMED
KEEP THE GATE ON FIXED RECORDS UNTIL THE AUDIT CLOSES RELEASE
ISCTF{one_record_per_byte_never_hides_a_thing} END OF NOTICE
```

## 要点

逐字节确定性加密 = 单表替换；再泄露一份「已知明文-密文」对照（自检文件），就是完整的选择明文码本攻击。
