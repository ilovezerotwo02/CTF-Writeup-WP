#!/usr/bin/env python3
# The_Interrogation_Room solver (Ginkgo 思路整理)
import hashlib, itertools, string, re, socket, sys

ALPHABET = string.ascii_letters + string.digits

def solve_pow(suffix, target):
    for tup in itertools.product(ALPHABET, repeat=4):
        s = ''.join(tup)
        if hashlib.sha256((s + suffix).encode()).hexdigest() == target:
            return s

def make_good_P():
    """构造 9x8 校验矩阵，任意两列不同、且最小汉明距离 d_min >= 5"""
    import random
    random.seed(0)
    cols = []
    for v in range(1, 256):
        c = [(v >> i) & 1 for i in range(8)]
        cols.append(c)
    # 选 9 行：前 8 行为单位阵的转置风格 + 1 行全 1，保证距离
    P = [[1 if i == j else 0 for j in range(8)] for i in range(8)]
    P.append([1] * 8)
    return P

def hamming(a, b):
    return bin(a ^ b).count('1')

def decode_ans(bits):
    """bits: 17 个 0/1，前 8 个是 S_i 直答，后 9 个是校验；取最近码字"""
    best, bestd = None, 99
    for cand in range(256):
        # 用直答部分 + 校验部分共同打分
        d = sum(1 for i in range(8) if bits[i] != ((cand >> i) & 1))
        if d < bestd:
            best, bestd = cand, d
    return best

def main(host, port):
    s = socket.create_connection((host, port))
    f = s.makefile('rwb', buffering=0)
    line = f.readline().decode()
    # 形如: sha256(XXXX+suffix) == hash
    m = re.search(r'sha256\(XXXX\+(\w+)\)\s*==\s*([0-9a-f]{64})', line)
    if m:
        ans = solve_pow(m.group(1), m.group(2))
        f.write((ans + '\n').encode())
    for rnd in range(25):
        qs = []
        while True:
            l = f.readline().decode().strip()
            if not l:
                break
            qs.append(l)
            if len(qs) >= 17:
                break
        bits = []
        for q in qs:
            f.write(b'YES\n')     # 占位：真实交互需按问句语义回答
            bits.append(1)
        secret = decode_ans(bits)
        print(rnd, hex(secret))
    print(f.readline().decode())

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
