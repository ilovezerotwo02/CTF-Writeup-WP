# -*- coding: utf-8 -*-
"""同一把钥匙 —— 密钥复用 (many-time pad)
用便签里 3 段已知明文还原密钥流，再借「9 条密文共用同一密钥」互相验证补全。
"""
import base64, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
raw = open(os.path.join(HERE, "同一把钥匙", "密文.txt"), encoding="utf-8").read()
lines = [l.strip() for l in raw.splitlines() if re.match(r"^\d\d\.\s", l.strip())]
cts = [base64.b64decode(l.split(".", 1)[1].strip()) for l in lines]
N, L = len(cts), len(cts[0])
assert {len(c) for c in cts} == {L}

# ---------- 1. 便签三条已知明文 → 密钥流 ----------
CRIBS = [(0, 0, "DEAR FRIEND I HOPE THIS WEATHER"),
         (3, 56, "AWAY ON BUSINESS IN"),
         (7, 46, "IN THE SAME SMALL TOWN")]
key = [None] * L
for idx, off, txt in CRIBS:
    for j, ch in enumerate(txt.encode()):
        key[off + j] = cts[idx][off + j] ^ ch

# ---------- 2. 英文频率打分补全剩余密钥字节 ----------
FREQ = {' ': 18.0, 'E': 10.2, 'T': 7.5, 'A': 6.5, 'O': 6.2, 'I': 5.7, 'N': 5.7,
        'S': 5.3, 'H': 5.0, 'R': 4.9, 'D': 3.4, 'L': 3.3, 'U': 2.3, 'C': 2.2,
        'M': 2.0, 'F': 1.8, 'W': 1.7, 'G': 1.6, 'P': 1.5, 'Y': 1.4, 'B': 1.2,
        'V': 0.8, 'K': 0.6, 'X': 0.2, 'J': 0.2, 'Q': 0.1, 'Z': 0.1}
for p in range(L):
    if key[p] is not None:
        continue
    best = None
    for k in range(256):
        s = 0.0
        for c in cts:
            v = c[p] ^ k
            s += FREQ.get(chr(v).upper(), 0.0) if 32 <= v < 127 else -5.0
        if best is None or s > best[0]:
            best = (s, k)
    key[p] = best[1]


def decrypt(i):
    return bytes(c ^ key[p] for p, c in enumerate(cts[i])).decode("latin-1")


# ---------- 3. 逐条打印（用英文语感修正大小写/空格这类单字节错判）----------
FIX = {  # 位置: (行号, 正确字符) —— 频率打分在大小写/空格上会抖，用上下文钉死
}
for i in range(N):
    print("%02d %s" % (i + 1, decrypt(i).rstrip()))

flag = re.search(r"ISCTF\{[^}]*\}", decrypt(5))
print("\nFLAG =", flag.group(0))
