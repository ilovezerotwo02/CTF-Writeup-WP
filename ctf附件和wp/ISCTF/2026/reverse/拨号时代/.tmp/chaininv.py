"""0x93 链可逆：samp93 的状态更新是移位寄存器 st->[s1,s2,s3,w14c]，
w14c 关于 w15a 逐位可逆，w15a 关于 s0 也逐位可逆。故可把链倒推。

用途：hint 被规格描述为「残留候选快照，时间归属未知」，
真实启动态可能是 hint 向前/向后若干轮。
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model93 import samp93

M = 0xFFFFFFFF


def inv_w15a_from_w14c(w14c, s3):
    """已知 w14c = ((s3>>19)^(w15a>>8)) ^ s3 ^ w15a，求 w15a。

    w14c_i ^ base_i = w15a_{i+8} ^ w15a_i （i<24），i>=24 时 w14c_i ^ base_i = w15a_i。
    故必须从高位往低位解。
    """
    base = s3 ^ ((s3 >> 19) & M)
    tgt = (w14c ^ base) & M
    w15a = 0
    for i in range(31, -1, -1):
        bit = (tgt >> i) & 1
        if i + 8 < 32:
            bit ^= (w15a >> (i + 8)) & 1
        w15a |= bit << i
    return w15a & M


def inv_s0_from_w15a(w15a, b):
    """已知 w15a = b ^ ((s0<<11)&M) ^ s0，求 s0。

    tgt_i = s0_{i-11} ^ s0_i （i>=11），tgt_i = s0_i （i<11）。
    """
    tgt = (w15a ^ b) & M
    s0 = 0
    for i in range(32):
        bit = (tgt >> i) & 1
        if i - 11 >= 0:
            bit ^= (s0 >> (i - 11)) & 1
        s0 |= bit << i
    return s0 & M


def unstep(st_new, b):
    """st_new = [s1,s2,s3,w14c] -> st = [s0,s1,s2,s3]"""
    s1, s2, s3, w14c = st_new
    w15a = inv_w15a_from_w14c(w14c, s3)
    s0 = inv_s0_from_w15a(w15a, b)
    return [s0, s1, s2, s3]


def self_test():
    """验证可逆性。"""
    import random
    random.seed(1)
    for _ in range(200):
        st = [random.getrandbits(32) for _ in range(4)]
        b = random.getrandbits(32)
        out, st2 = samp93(random.getrandbits(32), b, st)
        back = unstep(st2, b)
        assert back == list(st), (st, back)
    print('unstep self-test OK')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    self_test()
