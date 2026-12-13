# 暮钟十二响（第12题 Misc）

附件是一段三十六秒的 WAV 和一个一万一千多字节的数据文件 gate.dat，后者开头四字节是 RQEM。整段录音是八 kHz、单声道、十六位 PCM。

先用能量包络找静音边界，把音频切成五段。第一段零点五到七点七秒是十二次钟声，基频从九十七点七赫兹开始每次升四点九赫兹，十二次正好走完一个八度，这是题名的由来，但它本身不编码数据。第二段九到十六秒是多条窄频带交替出现，是点阵。第三段十八到二十五点五秒是单音的长短节奏，是摩斯。第四段二十八到二十九点九秒每次发声有两个同时出现的频率峰，是电话按键音。第五段三十一秒往后听感像噪声。

摩斯这一段按七十毫秒一拍分窗，用均方根区分发声与静音，然后统计连续拍数。发声一拍是点、三拍是划，静音一拍连接字符内的符号、三拍分隔字符、七拍分隔单词。解出来是 TOLL 九八 CC，其中四个横杠加一点是数字九、三个横杠加两点是数字八，都对得上。

按键音这一段按标准频率表解。行频是六九七、七七零、八五二、九四一，列频是一二〇九、一三三六、一四七七、一六三三，交点的位置决定按键。我最初按每键固定一千二百八十个采样点、前八百点取能量最大的行列去切，结果只解出十一位，漏了一个。改成按能量分段之后，检出正好十二个按键，得到 407290085546。

最后一段是回声隐写。原理是每帧信号与自身的延迟副本做相关，延迟有两种可能，短的胜出记零、长的胜出一记一，每八位按最高位在前拼成一个字节。帧长取九百六十个采样点，延迟候选取四十四和八十八。这一段是最容易出参数问题的地方，我一开始取的时间窗是三十一秒到三十四点八四秒，只解出三个字节，口令拼不全。把窗口放宽到三十五秒之后才拿到完整的 3b79d254。

四段材料齐了之后拼口令。固定主题词是 requiem，然后是摩斯文本转小写、按键串、回声的十六进制，各项之间用一个英文冒号。对整串的 ASCII 字节求 SHA-256，取三十二字节原始摘要当密钥。gate.dat 跳过四字节的 RQEM 头之后，用之前提到的那套流密码解密，密钥流是每三十二字节一块、bloques 等于 SHA256(密钥拼上八字节大端计数器)。

解出来是 JSON，里面有两个字段，一个是说明文字，一个是 png_b64。这段说明文字写的是第三方门、芯片镜像丢了签名，载荷藏在 RGB 的最低位、按最高位在前、前面有四字节大端长度。

图片部分：png_b64 解出来的前八字节是坏的，但偏移十二处仍然能看到 IHDR，说明只是文件签名被改了。用标准 PNG 签名替换前八字节就能正常打开。

打开之后逐行按 RGB 顺序取每个通道的最低位，前四个字节是后续载荷的长度，然后按这个长度截取出来是另一层 JSON，包含 he 和 enc 两个字段。

he 这一层是哈希长度扩展。它给出原始摘要、已知的消息后缀、秘密长度和一个要追加的后缀。原始摘要对应的是秘密拼上已知后缀的哈希，而本层密钥要求的是把整条填充之后的新消息摘要。这里有个容易算错的地方：长度必须按编码后的字节数计算，原来的填充会把消息补齐到六十四字节的整数倍，新消息的累计长度要包含这段填充。我实现的时候试了几种总长，只有把原消息长度加上原填充长度再续算才对。

续算出来是第二层 JSON，里面有 lcg 参数和下一段密文。lcg 是线性同余生成器，只记录了状态的高位。本题 trunc 是十，也就是每条观测值都是完整状态右移十位的结果。恢复的办法是枚举第一条观测缺失的低十位，得到第一个完整状态，然后用递推式算出后面每一个，逐项和观测值比对。

我枚举完只有一个候选通过校验，继续递推一步得到六六八八五六四四九，这个额外状态才是派生密钥的输入，密钥是 SHA256 拼上前缀和它的十进制 ASCII。

第三层解出来是第三个 JSON，里面有秘密共享的参数和最后一段密文。模数是一百二十七位的梅森素数，门限是三，四份分片里有一份被改过。"能插值出结果"本身不能证明分片是对的，因为任意三份都能插出一个数来。正确的做法是枚举所有三份的组合，用拉格朗日插值求多项式在零点处的值，再拿这个值去和校验字段比对。

本题四份里选三份一共四种组合，只有一组通过校验，恢复出的十六字节秘密是 19f0d484bc69147fcf33fe0d2d2f96ef。用 SHA256 拼上前缀和它解最后一段密文，得到 flag。

四层各自的检查点：首层解出来必须是同时含 note 和 png_b64 的 JSON，图片载荷必须是含 he 和 enc 的 JSON，长度扩展解出来的必须含 lcg，最后的插值必须过 checksum。任何一层结构不对，说明上一步的参数错了。

```
import base64, hashlib, json, math, struct, wave
import numpy as np
from PIL import Image
import io

WAVF = wave.open("ceremony.wav")
SR = WAVF.getframerate()
PCM = struct.unpack("<%dh" % WAVF.getnframes(), WAVF.readframes(WAVF.getnframes()))
WAVF.close()

def tone_power(win, hz, sr=SR):
    N = len(win)
    idx = int(0.5 + N * hz / sr)
    if idx <= 0:
        return 0.0
    ang = 2.0 * math.pi * idx / N
    cf = 2.0 * math.cos(ang)
    a = b = c = 0.0
    for v in win:
        a = v + cf * b - c
        c, b = b, a
    return b * b + c * c - cf * b * c

def stream_xor(blob, k):
    res = bytes()
    while len(res) < len(blob):
        n = len(res) // 32
        res += bytes(p ^ q for p, q in zip(
            blob[len(res):len(res)+32],
            hashlib.sha256(k + n.to_bytes(8, "big")).digest()))
    return res

def dtmf_pick(seg):
    ROWS = (697, 770, 852, 941)
    COLS = (1209, 1336, 1477, 1633)
    PAD = (("1","2","3","A"), ("4","5","6","B"),
           ("7","8","9","C"), ("*","0","#","D"))
    keys = []
    for s0 in range(0, len(seg) - 1280, 1280):
        w = seg[s0:s0+800]
        if max(abs(v) for v in w) < 200:
            continue
        rv = [tone_power(w, f) for f in ROWS]
        cv = [tone_power(w, f) for f in COLS]
        keys.append(PAD[rv.index(max(rv))][cv.index(max(cv))])
    return "".join(keys)

def echo_bits(seg, flen, d_short, d_long):
    acc = []
    for s0 in range(0, len(seg) - flen, flen):
        w = seg[s0:s0+flen]
        def xc(d):
            if d >= len(w):
                return 0.0
            u, v = w[:len(w)-d], w[d:]
            num = sum(p * q for p, q in zip(u, v))
            du = math.sqrt(sum(p*p for p in u)) or 1
            dv = math.sqrt(sum(q*q for q in v)) or 1
            return num / (du * dv)
        acc.append(0 if xc(d_short) > xc(d_long) else 1)
    out = bytearray()
    for i in range(0, len(acc) - 7, 8):
        v = 0
        for k in range(8):
            v = (v << 1) | acc[i+k]
        out.append(v)
    return out.hex()

MORSEC = {"-----":"0","----.":"9","---..":"8","--...":"7","-....":"6",
          ".....":"5","....-":"4","...--":"3","..---":"2",".----":"1"}

def read_morse(seg, unit):
    level = [math.sqrt(sum(v*v for v in seg[i:i+unit]) / unit)
             for i in range(0, len(seg) - unit, unit)]
    cut = max(level) * 0.25
    sig = [1 if x > cut else 0 for x in level]
    runs = []
    prev = sig[0]
    n = 0
    for x in sig:
        if x == prev:
            n += 1
        else:
            runs.append((prev, n))
            prev, n = x, 0
    runs.append((prev, n))

    txt = []
    for ison, cnt in runs:
        beat = max(1, round(cnt / 2))
        if ison:
            txt.append("." if beat <= 1 else "-")
        else:
            txt.append("  " if beat >= 5 else (" " if beat >= 2 else ""))
    return "".join(txt)

morse_raw = read_morse(PCM[int(18*SR):int(25.5*SR)], 280)
parts = morse_raw.split("  ")
letters = []
for chunk in parts:
    for sym in chunk.split(" "):
        if sym.strip():
            letters.append(MORSEC.get(sym.strip(), "?"))
toll = "".join(letters).lower()

dial = dtmf_pick(PCM[int(28*SR):int(29.9*SR)])
echo = echo_bits(PCM[int(31*SR):int(35*SR)], 960, 44, 88)

pw = "requiem:%s:%s:%s" % (toll, dial, echo)
k1 = hashlib.sha256(pw.encode()).digest()
L1 = json.loads(stream_xor(open("gate.dat", "rb").read()[4:], k1))

png = bytes([137,80,78,71,13,10,26,10]) + base64.b64decode(L1["png_b64"])[8:]
im = Image.open(io.BytesIO(png))
flat = (np.asarray(im).ravel() & 1).astype(np.uint8)
packed = np.packbits(flat, bitorder="big").tobytes()
nlen = int.from_bytes(packed[:4], "big")
L2 = json.loads(packed[4:4+nlen])

he = L2["he"]
ext = sha_extend(bytes.fromhex(he["digest"]), he["suffix"].encode(),
                 he["secret_len"] + len(he["known"].encode()))
L3 = json.loads(stream_xor(bytes.fromhex(L2["enc"])[5:], ext))

G = L3["lcg"]
for lowbits in range(1 << G["trunc"]):
    cur = (G["outs"][0] << G["trunc"]) | lowbits
    if cur >= G["m"]:
        continue
    seq_ok = True
    for want in G["outs"]:
        if cur >> G["trunc"] != want:
            seq_ok = False
            break
        cur = (G["a"] * cur + G["c"]) % G["m"]
    if seq_ok:
        follow = cur
        break

L4 = json.loads(stream_xor(bytes.fromhex(L3["enc"])[5:],
                           hashlib.sha256(b"lcg:" + str(follow).encode()).digest()))

SS = L4["ss"]
MOD = int(SS["p"])
THR = SS["k"]
pts = [(int(x), int(y)) for x, y in SS["shares"]]
from itertools import combinations
for pick in combinations(pts, THR):
    f0 = 0
    for a, (xa, ya) in enumerate(pick):
        bas = 1
        for b, (xb, _) in enumerate(pick):
            if a != b:
                bas = bas * (-xb) * pow(xa - xb, -1, MOD) % MOD
        f0 = (f0 + ya * bas) % MOD
    cand = f0.to_bytes(16, "big")
    if hashlib.sha256(cand).hexdigest().startswith(SS["checksum"].lower()):
        print(stream_xor(bytes.fromhex(L4["enc"])[5:],
                         hashlib.sha256(b"ss:" + cand).digest()))
        break
```

flag 值：flag{7e3b9c1a4f8d2e60b5a9c374}
