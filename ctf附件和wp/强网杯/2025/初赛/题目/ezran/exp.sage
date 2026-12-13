# ezran：GF(2) 解 MT19937 state -> 重放 -> 逆 shuffle
from sage.all import *
from random import Random
from Crypto.Util.number import long_to_bytes

N = 624
WORDS = 19968

def build_lr(gift):
    """gift: 3108 个 2 字节项；返回 (L, R)"""
    rows, rhs = [], []
    # 用符号 state 构造每轮的线性式（工程实现建议直接用 gf2bv）
    # 这里给出位级拼装的结构示意
    raise NotImplementedError("见 gf2bv 版本")

def recover(ct, gift):
    # 1) 解 GF(2) 线性系统得 MT state（略，见 iyheart/gf2bv 实现）
    # 2) setstate + 消耗 3108*2 次 getrandbits
    rng = Random()
    # rng.setstate((3, tuple(state + [624]), None))
    for _ in range(3108):
        rng.getrandbits(8); rng.getrandbits(16)
    # 3) 2025 次 shuffle 得置换
    idx = list(range(len(ct)))
    for _ in range(2025):
        rng.shuffle(idx)
    out = [''] * len(ct)
    for i, p in enumerate(idx):
        out[p] = ct[i]
    return ''.join(out)

if __name__ == '__main__':
    ct = "')9Lsu_4s_eb__otEli_nhe_tes5gii5sT@omamkn__ari{efm0__rmu_nt(0Eu3_En_og5rfoh}nkeoToy_bthguuEh7___u'"
    print(len(ct))
