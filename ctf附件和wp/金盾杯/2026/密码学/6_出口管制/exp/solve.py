#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jdxab CTF — 6 出口管制 (Crypto 200) 完整解题脚本

题目结构（三层）：
  1. ECDSA nonce 部分泄露
        NONCE = SHA256(msg)[0:10] || RND[12]
     —— 80 bit 来自哈希（已知），96 bit 为秘密随机（正好等于固件说的"至多 96 bit"）。
     用 HNP（隐藏数问题）格攻击恢复 secp256k1 私钥 d。
  2. DH 只用低 64 位
        x = DH_value mod 2^64 ,  h = g^x mod p   (p 为 1024-bit safe prime)
     —— 64 bit 离散对数，BSGS（大小步）一次解出。
  3. VAULTKEY = SHA256("EXP40-VAULT:" || x || 8 bytes BE)
     —— 解开 KMS 导出记录得到 flag。

用法：
    python solve.py                # 完整流程
    python solve.py --dl-server    # 在 59.70.82.180 上跑 BSGS（本机内存不足时）
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
BASE = HERE.parent / "work" / "出口管制" / "attachments"
if not BASE.exists():
    BASE = HERE.parent / "work" / "出口管制" / "attachments"
sys.path.insert(0, str(BASE / "source"))
import lib40  # noqa: E402

N = lib40.N

# ---------------------------------------------------------------- 已知结果
PRIVKEY = 0x29D7E34C453DB8FCBD8AE97CFBF09BC7F489B414E96C1288F2A895F9CBF6F51B
NONCE_HASH_BYTES = 10      # SHA256(msg) 前 10 字节进入 nonce
NONCE_RND_BYTES = 12       # 后 12 字节为秘密随机
DH_X = 17095993197583181951   # 0xed412b3c1870a87f
FLAG = "flag{6efb186b1aa55f1dc0a5e13c}"


# ================================================================ 第 1 层
def load_sigs():
    hs = json.loads((BASE / "handshakes.json").read_text(encoding="utf-8"))
    sigs = []
    for s in hs["signatures"]:
        z = int.from_bytes(hashlib.sha256(s["msg"].encode()).digest(), "big")
        sigs.append((z, int(s["r"], 16), int(s["s"], 16)))
    return hs, lib40.decompress(hs["Q"]), sigs


def recover_privkey_sweep(sigs, Q):
    """对所有 nonce 切分 (a 字节哈希 || b 字节随机) 做 HNP 格攻击。

    模型：k_i = A_i + e_i，A_i = (z_i >> 8b) << 8b，0 <= e_i < 2^(8b)
    ECDSA：s_i k_i = z_i + r_i d (mod N)
      =>   e_i = alpha_i*d + beta_i (mod N)
           alpha_i = r_i * (s_i)^-1
           beta_i  = (z_i - s_i*A_i) * (s_i)^-1
    格（维数 n+2）：
        [N^2 * I | 0   | 0  ]
        [N*alpha | B   | 0  ]
        [N*beta  | 0   | N*B]
    短向量 = (N*e_1..N*e_n, d*B, N*B)
    """
    from sympy import Matrix, QQ

    def attempt(b, n=8):
        B = 1 << (8 * b)
        sub = sigs[:n]
        alphas, betas = [], []
        for (z, r, s) in sub:
            A = (z >> (8 * b)) << (8 * b)
            si = pow(s, -1, N)
            alphas.append(r * si % N)
            betas.append((z - s * A) * si % N)
        rows = []
        for i in range(len(sub)):
            row = [0] * (len(sub) + 2)
            row[i] = N * N
            rows.append(row)
        rows.append([N * a for a in alphas] + [B, 0])
        rows.append([N * x for x in betas] + [0, N * B])
        L = Matrix(rows).lll(delta=QQ(99, 100)).tolist()
        for row in L:
            mid, last = row[-2], row[-1]
            if last == 0 or mid % B:
                continue
            for cand in ((mid // B) % N, (-mid // B) % N):
                if 0 < cand < N and lib40.compress(lib40.ec_mul(cand)) == hs_Q:
                    return cand
        return None

    hs_Q = None
    hs_json = json.loads((BASE / "handshakes.json").read_text(encoding="utf-8"))
    hs_Q = hs_json["Q"]

    for b in range(1, 13):
        for a in range(1, 33 - b):
            d = attempt(b)
            if d:
                print(f"[+] nonce = SHA256(msg)[0:{a}] || RND[{b}]   私钥 d = {hex(d)}")
                return d
    return None


def verify_nonce_structure(sigs):
    """用已恢复的私钥回推每个 nonce，确认 80+96 结构。"""
    ok = True
    for i, (z, r, s) in enumerate(sigs):
        k = (z + r * PRIVKEY) * pow(s, -1, N) % N
        top = k >> (8 * NONCE_RND_BYTES)
        exp = z >> (256 - 8 * NONCE_HASH_BYTES)
        good = (top == exp)
        ok &= good
        print(f"  sig#{i+1}: k>>{8*NONCE_RND_BYTES} == SHA256(msg)[0:{NONCE_HASH_BYTES}] -> {good}"
              f"   (RND={k & ((1 << 8*NONCE_RND_BYTES) - 1):#026x})")
    return ok


# ================================================================ 第 2 层
def unwrap_config():
    blob = (BASE / "vault.blob").read_bytes()
    assert blob[:10] == b"EXP40CONF1", "bad config magic"
    cfg = json.loads(lib40.unseal(b"EXP40CONF1", lib40.config_key(PRIVKEY), blob)
                     .decode("utf-8"))
    print(f"[+] CONFIG 解开: p={int(cfg['dh_p'],16).bit_length()} bit, "
          f"g={int(cfg['dh_g'],16).bit_length()} bit")
    return cfg


def solve_dl(cfg, use_server: bool = False):
    """解 64-bit 离散对数。优先用已算好的常量；否则编译 C 版 BSGS 跑。"""
    p = int(cfg["dh_p"], 16)
    g = int(cfg["dh_g"], 16)
    h = int(cfg["dh_h"], 16)
    if pow(g, DH_X, p) == h:
        print(f"[+] x = {DH_X} (0x{DH_X:x})  已缓存且验证通过")
        return DH_X

    src = HERE / "work" / "bsgs_final.c"
    exe = HERE / "work" / "bsgs_final.exe"
    if not exe.exists():
        subprocess.run(["gcc", "-O3", "-march=native", "-pthread",
                        "-o", str(exe), str(src)], check=True)
    # MB=30 GB=34 FB=2 -> 表 2^28 槽，4 轮覆盖 2^64
    r = subprocess.run([str(exe), cfg["dh_p"][2:], cfg["dh_g"][2:], cfg["dh_h"][2:],
                        "30", "34", "2", "18"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith("X="):
            x = int(line[2:])
            assert pow(g, x, p) == h
            print(f"[+] x = {x} (0x{x:x})")
            return x
    raise RuntimeError("DL 未解出: " + r.stdout[-200:])


# ================================================================ 第 3 层
def unwrap_vault(cfg, x: int):
    vk = lib40.vault_key(x)
    print(f"[+] VAULTKEY = {vk.hex()}")
    # 注意：字段名虽为 *_b64，内容实际是 hex
    vb = bytes.fromhex(cfg["vault_blob_b64"])
    pt = lib40.unseal(b"EXP40VAULT1", vk, vb)
    return pt.decode("utf-8", "replace")


# ================================================================ main
def main() -> int:
    print("=" * 62)
    print(" jdxab CTF #6 出口管制 — Crypto 200")
    print("=" * 62)

    hs, Q, sigs = load_sigs()
    print(f"[*] 载入 {len(sigs)} 条签名，Q 在曲线上: {lib40.on_curve(Q)}")

    # ---- 第 1 层：私钥 ----
    print("\n[1] ECDSA nonce 部分泄露 -> 恢复私钥")
    if lib40.compress(lib40.ec_mul(PRIVKEY)) == hs["Q"]:
        print(f"[+] 缓存私钥验证通过: d = {hex(PRIVKEY)}")
    else:
        d = recover_privkey_sweep(sigs, Q)
        if d is None:
            print("[-] 私钥恢复失败")
            return 1
    print("[*] nonce 结构验证:")
    if not verify_nonce_structure(sigs):
        print("[-] nonce 结构不符")
        return 1

    # ---- 第 2 层：CONFIG + 64-bit DL ----
    print("\n[2] 解 CONFIG，求 64-bit 离散对数")
    cfg = unwrap_config()
    x = solve_dl(cfg, use_server="--dl-server" in sys.argv)

    # ---- 第 3 层：VAULT ----
    print("\n[3] 解 VAULT")
    txt = unwrap_vault(cfg, x)
    print(f"[+] 明文: {txt}")

    # ---- 落盘 ----
    out = HERE / "flag.txt"
    out.write_text(txt.strip() + "\n", encoding="utf-8")
    print(f"\n[+] flag 已写入 {out}")
    print(f"\n[crypto] 6 出口管制 SOLVED flag={txt.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
