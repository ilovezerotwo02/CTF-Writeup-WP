"""ISCTF 2026 Reverse - taffy的FridaGate
用法: python solve.py
1) 从 Gate.decodeDigest() 还原 SHA-256 目标；
2) 用 Frida/CTF 短词表做组合爆破找到 25 字节 preimage；
3) 复现 rollingCheck，说明「不对劲的门」为什么必须靠 Frida hook 绕过。
"""
import hashlib, itertools, sys

# Gate.java: ENCODED_DIGEST[i] ^ 92（DIGEST_XOR）
ENCODED = [91,-91,-125,-75,65,-93,13,22,48,-4,110,76,-27,56,113,60,
           100,1,0,31,39,123,98,-104,7,106,59,18,15,69,78,-116]
TARGET = bytes(((x & 255) ^ 92) for x in ENCODED)
print("expected SHA-256 =", TARGET.hex())

WORDS = """frida fr1d4 gate g4t3 hook h00k me m3 you y0u is 1s the th3
2026 2o26 ctf isctf flag fl4g java smali dex apk rev r3v native n4t1v3
key k3y pass p4ss bypass byp4ss easy 34sy fun win w1n ok 0k yes y3s
god g0d root r00t blue blu3 shark sh4rk now n0w go g0 home h0me one 0ne
door d00r open 0p3n true tru3 patch p4tch hash h4sh check ch3ck""".split()
WORDS = list(dict.fromkeys(WORDS))

def candidates():
    """长度恰为 18 的 '_' 连接词组（前缀 ISCTF{ + 18 + } = 25 字节）"""
    def walk(prefix, depth):
        if depth == 4:
            if len(prefix) == 18:
                yield prefix
            return
        for w in WORDS:
            p = prefix + '_' + w if prefix else w
            if len(p) <= 18:
                yield from walk(p, depth + 1)
    for w in WORDS:
        yield from walk(w, 1)

flag = None
n = 0
for p in candidates():
    for s in ("ISCTF{" + p + "}", "ISCTF{" + p):
        n += 1
        if hashlib.sha256(s.encode()).digest() == TARGET:
            flag = s
            break
    if flag:
        break
assert flag, "dictionary miss"
print("tried", n, "candidates")
print("flag =", flag)
assert len(flag) == 25 and flag.startswith("ISCTF{") and hashlib.sha256(flag.encode()).digest() == TARGET

# ---- 复现 rollingCheck（Gate.java 的「不对劲的门」）----
M = 0xffffffff
def stir(x, y):
    z = ((73244475 * y) & M) ^ x
    z = ((z << 9) | (z >> 23)) & M
    z = (z + 2135587861) & M
    return (z >> 16) ^ z

b = flag.encode()
cursor, value, guard = 5, 55, 38177486
while cursor < len(b) - 1:
    value = ((value << 3) | (value >> 5)) & 255           # 8-bit ROL 3
    value = ((cursor * 7) + (value ^ b[cursor])) & 255
    guard = stir(guard, value + cursor)
    cursor += 1
    # opaqueEven(guard) == x*(x+1) 恒为偶数 → 恒 true，phase=85 是死代码
    if ((guard * guard + guard) & 1) == 0:
        pass
    else:
        value ^= 165
print("rollingCheck final value =", value, " required =", 112 ^ 167,
      " -> passes:", (value ^ 167) == 112)
print("=> 正确 flag 也过不了这道门，必须用 Frida hook 让应用接受它")
