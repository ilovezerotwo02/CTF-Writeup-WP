# 盲区回执（第27题 Misc）

附件里有两份压缩包，第一层解开后有 downlink.pcapng、receiver.exe 和 station.png 三个文件。

station.png 的截图信息是整道题的路标。上面标着活跃会话 4B17、每组三片数据加一片异或校验、校验用 CRC16 的 CCITT-FALSE 变体。右下角还有一行镜像会话 4B71 已过期的提示。这个 4B71 和 4B17 只是高低字节互换，非常容易看混，而它是个陷阱。如果按镜像会话去拼账本，结构完全合法、CRC 也过，但到了图像那一层就拿不到 TAP1 开头的头。图片里还有两个 tEXt 块，各存一条缓存回执，都返回 REJECT，同样是干扰。

流量一共五十三个包。自定义协议的头十八字节按大端解析，前四字节是 FXR1，之后依次是会话号、分组号、片编号、每组片数、片长、账本总长和 CRC。本题会话号是 4B17，共六组，每组四片，片长四十八，账本长七百四十。

CRC 用的是 crc_hqx，初始值 0xffff，覆盖范围要跳过第 16 到 17 字节那个 CRC 字段本身，其余全算。

清理下来有四个坏包和两个通过 CRC 的重复包。按分组号和片编号去重之后，组零和组三缺数据片一，组一和组四缺数据片零。

每组前三片是数据、第四片是异或校验，所以缺任何一片都能从另外三片算回来。补完按顺序拼接，取前七百四十字节，得到账本。

账本头二十字节按小端解析，前四字节是 RCP1，接着是版本一、一个种子、正文长度七百二十和正文的 CRC32。那个种子是 0xbd1d4b17，低十六位是会话号。

第二层是图像。receiver.exe 的用法里写了输入是无头部的 512x256 RGB8，所以要用 Pillow 把 station.png 解成按行排列的原始字节写出去，不能直接对 PNG 做最低位。反汇编 0x1400029e4 起始的那段代码用账本种子确定读取位置和步长：位置是种子对图像字节数取模，步长是种子右移八位之后按位或一、再对字节数取模，如果步长是三的倍数就加二。

那个按位或一是为了保证步长是奇数，加二是为了保证不是三的倍数，两个约束合起来是为了让采样能覆盖三个通道。

本题起点是三十四万六千九百零三，步长是二十万四千一百零七。每次取一个字节的最低位，然后位置前移一个步长再取模，总共读五十六字节。结果以 TAP1 开头，末尾四字节是前面五十二字节的 CRC32。

这五十六字节里的参数很关键。偏移四处是账本异或掩码的种子分量，偏移八处是最终状态掩码，偏移十二处是初始状态，偏移十六处是判定目标，偏移二十处是 Feistel 的混入常量，偏移二十四处是四个三十二位轮密钥，偏移四十处是两个初始链值，偏移四十八处是八字节分块的处理顺序。本题判定目标那条是要求状态与掩码相与等于 0x08084001。

第三层：账本正文用 xorshift32 掩码编码，初始状态是账本种子异或 TAP 里的种子。掩码的生成是每次把状态异或上左移十三位、右移十七位、左移五位的结果，每步截到三十二位，然后按小端取四字节和正文异或。解出来是四十五条指令，每条八字节加两个三十二位字段。

操作码有五种。0xB4 是循环左移状态，0x73 是异或常数，0x51 是状态异或上自身左移若干位，0xE2 是状态异或上自身右移若干位，0xA9 是比对输入特征、失败时把记录里的掩码异或到状态上。

关键在于，前四种在 GF(2) 上都是线性变换。旋转、移位、异或，全是线性。只有 0xA9 是条件分支，但它的效果可以写成状态异或上一个条件值，也就是失败时贡献一个固定向量。

先把所有 0xA9 当成匹配处理、其余照常执行，得到基准状态 0x292c5513。拿它和最终掩码相与，正好等于判定目标。这说明基准状态已经满足了，翻译过来就是所有条件分支都不能走坏路径。

接下来对每一条 0xA9 单独算它的失败贡献。取它的掩码，让它经过这条指令之后所有指令的线性变换，最后和判定掩码相与。传播的时候有个技巧：后续的异或常数指令在差值传播里可以直接跳过，因为把两个状态各自的常数异或掉，差值里常数就相消了。也就是说你传播的是差值，不是状态。

算完四十五条，结果分三类。第一类贡献为零，编号是二、十一、十八、三十二、三十四、四十一，失败不影响判定。第二类是成对抵消，十三和二十五的条件相同、贡献都是 0x40000025，二十和二十三贡献都是 0x08000021，两两异或之后为零。第三类是真正有约束的，编号四、六、九、十六、二十七、三十、三十七、三十九，这八个贡献向量在 GF(2) 上秩为八。

那两对抵消意味着，如果两条都失败，贡献异或之后为零，判定反而通过；如果只失败其中一条，判定失败。所以"所有比对必须成功"这个思路是错的。

八个线性独立的贡献向量要求它们的异或为零，每条贡献依赖那条比对的特征值，而特征值之间也互相引用，依赖顺序是四、二十七、十六、九、三十九、三十七、六、三十。按这个顺序每次只有一个未知，依次解出八个三十二位特征字。

比对条件的形状是某个字异或上另一个字循环右移若干位、再整体循环左移若干位，等于期望值。识别"条件相同"的办法是对期望值逆转最后的循环左移，得到的是同一个中间表达式就是同一个条件。

第四层是 Feistel 逆向。原程序把输入限制二十九字节，尾部追加 80 00 00 凑成三十二字节，分成四个八字节块。每块按小端拆成两个三十二位字，按截图给的顺序处理，本题是 2、0、3、1，不是自然序。

轮函数的细节：第一项是右半加轮号乘黄金比例常数再加轮密钥，密钥下标是块号加轮号减一对四取模，也就是依赖块号和轮号两者，不只是轮号。旋转量是块号加一乘三加四加轮号减一乘五，对三十一取模再加一，不是三十二，避免零位移。第二项是右半循环左移十一位加另一个轮密钥。最后整体循环左移之后异或第二项、再异或混入常量的循环移位。

正向一轮是左右交换、右半异或轮函数结果；逆向一轮是左半异或轮函数结果、再左右交换。逆向时轮函数的参数是当前左半，不是右半。

用八个特征配成四组做十轮逆运算，去掉分块前的异或，按 2、0、3、1 还原顺序，得到 flag 里包着 NONO_this_is_fake_f1lAg 和尾部填充。

名字已经说明它是假的。这个二十九字节能让原程序输出 ACCEPT，但它只是回执，花括号里的内容是下一层压缩包的密码。

用这个密码解开第二层压缩包，里面是一个文本文件，内容是 24q8n79r-u36l-79op-ftbs-tfi85hos8bkp，看着像 UUID 但字母全是错的。

这里第五层有个藏得很深的线索。压缩包中央目录结束记录从偏移一百七十八开始，注释长度字段是零，记录在一百结束，而文件总长是二百零五。多出来的五个字节是 238XX，它在任何标准结构之外。unzip 列不出来，读 ZIP 注释也读不到，只有对比文件实际大小和结束记录位置才能发现。

密文的数字和连字符位置已经符合 UUID 的排布，所以只对字母做自密钥维吉尼亚替换。规则有两个不对称点：只有字母消耗密钥位，数字和连字符原样通过但仍然要追加；追加的是明文的大写形式，不是密文。第二点决定了必须顺序解密。

密钥前缀二三八已知，用前三个密文字母 q、n、r 去定标，位移分别是十一、十二、十七，解出 f、b、a。这里减的基准是大写 A，不是小写 a，这一点搞错整个解密全错。

后两位 XX 当两位十进制数遍历。直接按原样解出来的串含非十六进制字符，不合格。用 UUID 第四版的约束筛，也就是全部字符是十六进制、第十三位是四、第十七位落在八到 b 之间，剩下八个候选。这八个全部合法，格式约束不足以定唯一解，最终要靠平台判定。

```
import struct, binascii, re, zlib

PKT = open("downlink.pcapng", "rb").read()
TAG = b"FXR1"
SESS = 0x4B17

def walk_packets(buf):
    at = 0
    while True:
        at = buf.find(TAG, at)
        if at < 0:
            return
        if at + 18 > len(buf):
            return
        sess, grp, idx, tot, slen, tlen, crc = struct.unpack(">HHBBHIH", buf[at+4:at+16])
        chunk = buf[at+18:at+18+slen]
        if sess == SESS and len(chunk) == slen:
            calc = binascii.crc_hqx(buf[at:at+16] + chunk, 0xFFFF)
            if calc == crc:
                yield grp, idx, chunk
        at += 18 + slen

buckets = {}
for grp, idx, chunk in walk_packets(PKT):
    buckets.setdefault(grp, {})[idx] = chunk

book = bytearray()
for grp in sorted(buckets):
    shards = buckets[grp]
    if len(shards) == 3 and 3 not in shards:
        size = max(len(v) for v in shards.values())
        mix = bytearray(size)
        for v in shards.values():
            for i, byte in enumerate(v):
                mix[i] ^= byte
        shards[3] = bytes(mix)
    for slot in (0, 1, 2):
        if slot in shards:
            book += shards[slot]

head = bytes(book[:740])
magic, ver, sd, bodylen, bodycrc = struct.unpack("<4sHHIII", head[:20])
assert magic == b"RCP1"

TOT = 512 * 256 * 3
cursor = sd % TOT
step = ((sd >> 8) | 1) % TOT
if step % 3 == 0:
    step += 2

canvas = open("raster.rgb", "rb").read()
acc = []
for _ in range(56 * 8):
    acc.append(canvas[cursor] & 1)
    cursor = (cursor + step) % TOT
tap = bytes(int("".join(map(str, acc[i:i+8])), 2) for i in range(0, len(acc), 8))
assert tap[:4] == b"TAP1"

reg = (sd ^ struct.unpack("<I", tap[4:8])[0]) & 0xFFFFFFFF

def step32(s):
    s ^= (s << 13) & 0xFFFFFFFF
    s ^= s >> 17
    s ^= (s << 5) & 0xFFFFFFFF
    return s & 0xFFFFFFFF

plain = bytearray()
for off in range(0, bodylen, 4):
    reg = step32(reg)
    ks = struct.pack("<I", reg)
    for k in range(4):
        if off + k < bodylen:
            plain.append(head[20+off+k] ^ ks[k])

ct = "24q8n79r-u36l-79op-ftbs-tfi85hos8bkp"
ks = list("238XX")
buf = []
ki = 0
for ch in ct:
    if "a" <= ch <= "z":
        sh = (ord(ks[ki].upper()) - 65) % 26
        ch = chr(97 + (ord(ch) - 97 - sh) % 26)
        ki += 1
    buf.append(ch)
    ks.append(ch.upper())
print("".join(buf))
```

flag 值：flag{24f8b79a-d36b-49dc-acac-bfc85ecd8aec}
