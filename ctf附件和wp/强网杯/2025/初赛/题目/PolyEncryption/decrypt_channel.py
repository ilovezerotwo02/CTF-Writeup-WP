#!/usr/bin/env python3
# PolyEncryption：两套 AES-CBC 参数（siestazzz 逆向所得）
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from hashlib import sha256

# 1) net <-> python 通道
IV1 = b"getAgentProperties"[:16]
KEY1 = bytes.fromhex(sha256(b"jdk.internal.vm.VMSupport").hexdigest())

# 2) Java <-> dll 通道（dnspy 动调取出）
IV2 = bytes.fromhex("0000000000008CAB20E0EB5D0E419101")
KEY2 = bytes.fromhex("F8963561A24B24F219999D30D026F942"
                     "1CFA89731CAFE47E47560A3AAF557559")

def dec(enc, key, iv):
    return unpad(AES.new(key=key, iv=iv, mode=AES.MODE_CBC).decrypt(bytes(enc)), 16)

if __name__ == "__main__":
    m = bytes.fromhex("6daa1e503302167108fdb63a1ef90ee9")
    print(dec(m, KEY1, IV1))
