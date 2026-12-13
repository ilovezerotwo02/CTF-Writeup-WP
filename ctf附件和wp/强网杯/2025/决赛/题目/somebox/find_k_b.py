#!/usr/bin/env python3
# somebox: 从连续密钥序列恢复 LCG 参数 k, b
# a[n] = k * a[n-1] + b  (mod 2**64)
MASK = (1 << 64) - 1


def recover_k_b(seq):
    """seq: 至少 3 个连续密钥值（int）"""
    assert len(seq) >= 3
    a0, a1, a2 = seq[0], seq[1], seq[2]
    dx = (a1 - a0) & MASK
    dy = (a2 - a1) & MASK
    # dy = k * dx (mod 2**64)，dx 可能是偶数，先约掉 2 的幂
    t = 0
    while dx != 0 and (dx & 1) == 0 and t < 64:
        dx >>= 1
        dy >>= 1
        t += 1
    if dx == 0:
        raise ValueError("退化序列，无法恢复 k")
    mod = 1 << (64 - t)
    k = (dy * pow(dx, -1, mod)) % mod
    # k 在 mod 2**(64-t) 下确定，高位用后续项验证
    for cand in range(k, 1 << 64, mod):
        b = (a1 - cand * a0) & MASK
        if all((cand * seq[i] + b) & MASK == seq[i + 1] for i in range(len(seq) - 1)):
            return cand, b
    raise ValueError("未能恢复 k")


if __name__ == '__main__':
    # 示例：自洽性验证
    K, B, A = 0x1234567890abcdef, 0xfedcba9876543210, 0x1111
    seq = []
    for _ in range(6):
        A = (K * A + B) & MASK
        seq.append(A)
    print("recover:", hex(recover_k_b(seq)[0]), hex(recover_k_b(seq)[1]))
    print("expect :", hex(K), hex(B))
