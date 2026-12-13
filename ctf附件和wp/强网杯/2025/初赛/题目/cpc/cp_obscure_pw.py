#!/usr/bin/env python3
# cpc：Check Point obscure_au_pw 解密（W&M 算法）
# 参考 https://gist.github.com/rxwx/47cab53bb867e4b631685af62db335e8
KEY_STR = ("ModifiedFwPropertySheetWithOKTheSheetIDS_LDAP_AU_PROPERTIES"
           "NULL0FW_WP_OBJECTS")

def decode(hexstr):
    raw = bytes.fromhex(hexstr)[::-1]      # 反转字节序
    assert raw[-6:] == b"11TRAC", raw[-6:]
    return raw[:-6]

def decrypt(hexstr):
    raw = decode(hexstr)
    return "".join(chr(b ^ ((ord(KEY_STR[i % len(KEY_STR)]) - 0x20) & 0xFF))
                   for i, b in enumerate(raw))

if __name__ == "__main__":
    ct = ("5d5b4d42424e3e292e174a3c315c4d18793c2142657223174a2062601a3c2327"
          "5625433375391939702b41")
    print(decrypt(ct))
