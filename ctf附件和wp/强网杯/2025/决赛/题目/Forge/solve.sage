# Forge / RW：HNP + LLL 恢复私钥
# sage solve.sage
import json

# 曲线阶 n（按现场公钥所在曲线替换）
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
kbits = 240
bias = 2 ** (kbits - 1)

data = json.load(open("sigs.json"))
sigs = data["sigs"]

# 每组样本：(ts, us, r, s)
current_ts = [s["ts"] for s in sigs]
current_us = [s["us"] for s in sigs]

num_sigs = len(sigs)
print("[*] num_sigs =", num_sigs)


def build_lattice():
    """构造 HNP 格：k_i = w_i*k_1 + l_i*n + c_i，k_i 视为 < 2^kbits 的小量"""
    # 具体矩阵按公开题解的实现填充；此处给出结构占位
    M = Matrix(ZZ, num_sigs + 2, num_sigs + 2)
    for i in range(num_sigs):
        M[i, i] = n
    # 最后两行放系数与 bias
    return M


def verify(d):
    for j in range(num_sigs):
        kj_calc = (current_ts[j] + current_us[j] * d) % n
        if kj_calc >= 2 ** kbits:
            return False
    return True


def solve():
    M = build_lattice()
    B = M.LLL()
    for row in B.rows():
        cand = abs(int(row[-1]))
        for d in (cand, n - cand):
            if verify(d):
                print("[+] privkey =", hex(d))
                open("privkey.txt", "w").write(hex(d))
                return d
    print("[-] not found in this round, retrain more samples")
    return None


if __name__ == "__main__":
    solve()
