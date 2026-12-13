# sk：格攻击恢复 pt 并提交（W&M 思路）
from sage.all import *
from pwn import *
from Crypto.Util.number import long_to_bytes, bytes_to_long

def solvem(P, Q, PP, QQ, p):
    M = block_matrix([[
        matrix(P + [PP]).T * 2**1000,
        matrix(Q + [QQ]).T * 2**1000,
        1
    ]])
    L = M.LLL()
    for U in L.rows():
        if U[3] == 0 or U[4] == 0 or U[5] == 0:
            continue
        if (U[4] / U[3] - U[5] / U[4]) % p == 0:
            return int(U[4] / U[3]) % p
    return None

def encrypt(pk, pt):
    P, Q, p = pk
    pt = bytes_to_long(pt)
    PP = QQ = 0
    for i in range(2):
        for j in range(3):
            t = (u[i] * pow(pt, j, p)) % p     # u 由服务端随机给出，本地复现时自选
            PP += P[i][j] * t
            QQ += Q[i][j] * t
    return PP, QQ

def main(host, port):
    io = remote(host, port)
    # 1) 收 (P, Q, p, PP, QQ)
    P, Q, p, PP, QQ = recv_params(io)
    pt = solvem(P, Q, PP, QQ, p)
    assert pt is not None
    # 2) 用服务端给的第二组公钥加密同一个 pt 提交
    pk2 = recv_pk(io)
    ct = encrypt(pk2, long_to_bytes(pt))
    io.sendline(str(ct).encode())
    io.interactive()

if __name__ == "__main__":
    main("47.104.146.31", 7777)
