#!/usr/bin/env python3
# tradre：异或两层 key 后做 AES-128-ECB 解密
from binascii import unhexlify

xor_key1 = unhexlify("f844c6bab1e50e3ba24bb5aa4a89c7a019bdec5edec1c38775e6127161eaf459")
xor_key2 = unhexlify("e28b553869fa80c2644e7fe7130614c5c013d3126bbdf2c788443e09e8a38330")
enc = b'Congratulations! This is the correct flag!'
encs = [bytearray(enc[:16]), bytearray(enc[17:])]
for i in range(2):
    for j in range(16):
        encs[i][j] ^= xor_key1[i * 0x10 + j] ^ xor_key2[i * 0x10 + j]
print(b''.join(encs).hex())
# 59a0fde5aa7efa8caa64be2436e1a0448dc6563f9515426089ca4958ea26051b
# 交给 AES-128-ECB/NoPadding 解密:
# key = f470bbc031caee5e58b272ea02f3ffe6
