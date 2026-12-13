# 众口铄金（第11题 Misc）

题目给了四个文件，wallpaper.png、gate.bin、policy.bin.enc 和 vault.blob。gate.bin 打开一看是明文 JSON，里面把整条链路的设计写得清清楚楚，包括隐写怎么取、两个加密文件用什么密钥派生、密码的枚举规则、PBKDF2 的参数。出题人把规格说明书直接给了，剩下的工作全在实现细节上。

第一步是从壁纸里取 32 字节密钥。规格里写的是"pixel bytes row-major, skip each row's filter byte; take LSBs MSB-first"，后半句容易被忽略。我最初用 Pillow 的 getdata() 直接读像素，取出来前六字节不是 STEGO1。原因是 getdata() 返回的是已经做过反过滤的像素值，而隐写是按 PNG 的原始扫描线写进去的，两者在 filter type 不为 0 的行上会有差别。正确做法是手工解析 IDAT，解压后得到未反过滤的字节流，按 stride 加一的方式切行，每行跳过头一个 filter byte，再逐个取最低位。640x400 的 RGB 图一共 768000 个通道值，但实际只有前 304 位有内容，取前 38 个字节就够。

拿到 STEGO1 后面的 32 字节之后，去解 policy.bin.enc。这个文件和 vault.blob 用的是同一套流密码，密钥流按 32 字节一块，每一块是 SHA256(密钥 拼上 8 字节大端计数器)，计数器从零开始，最后一块只取需要的长度。区别只在头标记和密钥标签，policy 用 POLICY1 加 SHA256(b"policy:" 拼 stego_key)，vault 用 VAULT1 加 SHA256(b"vault:" 拼密码)。policy 解出来是 JSON，里面 model.score 是一张 729 行 26 列的矩阵，plen 是 12，alphabet 是小写字母表。

这个矩阵的索引方式需要留意。n 是 26，BOS 取 26，上下文编号是 p2 乘 27 加 p1，所以整个空间是 27 乘 27 等于 729 行，和矩阵行数正好对上。第一个字符的上下文是 (BOS, BOS)，也就是 728；第二个字符的上下文是 (BOS, c0)；之后每个字符的上下文是前两个字符。所有位置的分数加起来就是密码的总分，枚举顺序是先按总分升序，同分之内按字典序。

我在状态递推上卡了一阵。最初的写法是每次都用原始字符重算上下文，27 乘 c[i-2] 加 c[i-1]。这在多数情况下和正确结果一致，但上下文编号本身是个 0 到 728 的索引，从它恢复 p1 必须用取模 27，而不是靠减去 27 倍的 p2。把递推改成 27 乘 (ctx 模 27) 加新字符之后，BOS 那个状态才能正确转移。

接下来是搜索。我先硬枚举，从总分 27 开始往上跑。实测每一层的候选数是这样增长的：27 分 1881 个，28 分 10837 个，29 分 54733 个，30 分 229836 个，31 分 844563 个，32 分 2750114 个，33 分 8048303 个。每层大概乘三点五。跑到 33 分时累计一千一百九十四万个候选，二十进程跑 PBKDF2 花掉五十四分钟，一个都没中。这时候我意识到正确答案根本不在低分段。

换个思路。既然不能顺着数，那就想办法直接跳。定义一个三参数函数，表示还要填 r 个字符、在给定上下文下、恰好再花 b 分的时候有多少种填法。它的递推很直接：填满十二个字符且预算刚好为零算一种，否则对二十六个字母求和，把当前字符的代价从预算里扣掉、上下文换成新的继续算。边界上加两条剪枝，如果剩余预算比 r 乘全矩阵最小值还小、或者比 r 乘全矩阵最大值还大，直接返回零。

有了这张表，按排名定位就是常数时间。当前前缀接上某个字符之后有八百种后续填法，而我要找同层里排第一千的候选，那就跳过这八百个，去下一个字符分支里找排第二百的。这样一千二百多亿的排名不需要真的数到那里。

但表格只能跳，推不出排名。预筛做法是：先只用 SHA256-CTR 解 vault 的头一块，看是不是以 flag 花括号开头。SHA256-CTR 解首块只做一次哈希，而 PBKDF2 迭代一千次要一千次哈希，两者差三个数量级。用这个预筛之后，真正需要跑 PBKDF2 的候选从一千多亿降到个位数。

最终结果落在第五十分层，排名是 126272692211，密码 jipsqeblgxes。回代验证 PBKDF2 与 gate.bin 里的 target 一致，再解 vault 得到 flag。



```
import hashlib, json, struct, zlib

def scan_png_chunks(blob):
    """返回 (宽, 高, 色彩类型, IDAT 拼接)"""
    assert blob[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10])
    at = 8
    wh = ct = 0
    acc = []
    while at < len(blob):
        size = struct.unpack(">I", blob[at:at+4])[0]
        tag = blob[at+4:at+8]
        if tag == b"IHDR":
            wh = struct.unpack(">II", blob[at+8:at+16])
            ct = blob[at+17]
        elif tag == b"IDAT":
            acc.append(blob[at+8:at+8+size])
        elif tag == b"IEND":
            break
        at += 12 + size
    return wh[0], wh[1], ct, b"".join(acc)

def bit_harvest(width, height, comps, raw):
    """逐行跳 filter byte 取 LSB"""
    rowlen = width * comps
    got = []
    for ry in range(height):
        start = ry * (rowlen + 1) + 1
        for byte in raw[start:start+rowlen]:
            got.append(byte & 1)
    return got

def pack_msb(bits):
    out = bytes()
    for i in range(0, len(bits) - 7, 8):
        val = 0
        for k in range(8):
            val = (val << 1) | bits[i+k]
        out += bytes([val])
    return out

def ctr_decrypt(seedkey, ciphertext):
    res = bytes()
    blk = 0
    while len(res) < len(ciphertext):
        ks = hashlib.sha256(seedkey + blk.to_bytes(8, "big")).digest()
        take = ciphertext[len(res):len(res)+32]
        res += bytes(x ^ y for x, y in zip(take, ks))
        blk += 1
    return res

def suffix_table(S, ctxs, cost_hi, cost_lo):
    """自底向上填表：suf[r][ctx][b] 表示还剩 r 步、预算 b 的填法数"""
    R = 12
    suf = {}
    for c in ctxs:
        for b in range(0, cost_hi * R + 1):
            suf[(0, c, b)] = 1 if b == 0 else 0
    for r in range(1, R + 1):
        for c in ctxs:
            row = S[c]
            for b in range(0, cost_hi * R + 1):
                tot = 0
                for ch in range(26):
                    cst = row[ch]
                    if cst > b:
                        continue
                    nxt = 27 * (c % 27) + ch
                    tot += suf.get((r - 1, nxt, b - cst), 0)
                suf[(r, c, b)] = tot
    return suf

def rank_to_pwd(suf, S, score, rank, abc):
    pwd = []
    c = 728
    b = score
    for pos in range(12):
        for ch in range(26):
            cst = S[c][ch]
            if cst > b:
                continue
            nxt = 27 * (c % 27) + ch
            cnt = suf.get((11 - pos, nxt, b - cst), 0)
            if rank < cnt:
                pwd.append(abc[ch])
                c = nxt
                b -= cst
                break
            rank -= cnt
    return "".join(pwd)

def looks_flag(seedkey, blob):
    head = ctr_decrypt(seedkey, blob[7:39])
    return head.startswith(b"flag{")

raw_png = open("wallpaper.png", "rb").read()
W, H, CT, IDAT = scan_png_chunks(raw_png)
bits = bit_harvest(W, H, 3, zlib.decompress(IDAT))
payload = pack_msb(bits)
skey = payload[6:38]

gate = json.loads("{" + open("gate.bin").read().split("{", 1)[1])
policy = json.loads(ctr_decrypt(hashlib.sha256(b"policy:" + skey).digest(),
                                open("policy.bin.enc", "rb").read()[7:]))
S, abc = policy["model"]["score"], policy["model"]["alphabet"]

hi = max(max(r) for r in S)
lo = min(min(r) for r in S)
suf = suffix_table(S, range(729), hi, lo)
pwd = rank_to_pwd(suf, S, 50, 126272692211, abc)

salt = bytes.fromhex(gate["salt"])
tgt = bytes.fromhex(gate["target"])
assert hashlib.pbkdf2_hmac("sha256", pwd.encode(), salt,
                           policy["pbkdf"]["iters"], len(tgt)) == tgt
print(ctr_decrypt(hashlib.sha256(b"vault:" + pwd.encode()).digest(),
                  open("vault.blob", "rb").read()[7:]).decode())
```

flag 值：flag{bb8e9f9bfae4c7e26bf2881e}
