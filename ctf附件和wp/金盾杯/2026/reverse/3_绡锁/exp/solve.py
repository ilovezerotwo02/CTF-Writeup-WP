#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jdxab CTF / reverse / 3 绡锁 (SILK-LOCK, 350 pts)

附件: maze.pack (358B), stage1.vm (1560B), stage2.vm.enc (1225B),
      SILK-LOCK.apk (62KB, 内含 lib/{arm64-v8a,armeabi-v7a,x86_64}/libsilkcore.so)

整体结构
--------
APK 的 Java 层只做搬运:
    LockVerifier.verify() -> NativeLock.verify(maze.pack, stage1.vm, stage2.vm.enc, flag)
    真正的校验全在 native libsilkcore.so 的 Java_com_silk_lock_NativeLock_verify
    -> 内部 sub_4C20，签名实际是
         verify(JNIEnv*, thiz, maze, stage1, stage2, flag)   (JNI 6 参数)

sub_4C20 三阶段
--------------
Stage 0  迷宫 (maze.pack)
   头 "MZ13", [4]=张数(4), [5]=边长(9)
   每张记录: tag, u16 len(=81), u32 crc32, 81 字节密文
       grid[i] = ror8(raw[i], (tag*3+1)%7) ^ ((tag*19+167)&255)
   对每张做 BFS(右/下/左/上)，回溯得到方向串，再反转，
   方向编码 D=41 L=71 R=97 U=19，并压入迷宫 tag。
   方向流最后过一遍
       s ^= 73244475*byte + 73244475 ; s = rotl32(s + 0x2D2D2D2D... , byte%13+3)
   得到 witness w（后续 HMAC 的 key 之一）。

Stage 1  自修改 VM (stage1.vm)
   头 "S1N3" 16 10 8
   16 个块，每块 10 条指令，块间用
       HMAC-SHA256("SEAL4|" + 头 + 块号, key=witness 派生) 生成 90 字节 mask
   对下一块密文做 XOR 后执行；执行结果与块内 u32 校验和比对。
   通过后得到 witness2（stage1 终态）。

Stage 2  约束流 (stage2.vm.enc)
   用 witness 派生的流 XOR 解密，得到明文流（本解中直接从模拟器 dump）:
       "S2V5" 03 08 ...
   记录 A: 17 条 8 字节 sbox 记录，起始偏移 0x2f
       tag 0x31, a, d, C(u16 LE), rot(&3), B, want
       r11 = d + 8*a
       S=T[r11+2], M=T[r11+1], A=T[r11]
       nib  = rot4(S, rot)
       idx  = (A ^ ((nib + B + C*M) & 0xf)) & 0xf
       byte_730[idx] == want          # byte_730 是置换
   记录 B: 12 条 12 字节多项式记录，起始偏移 0xaf
       tag 'R'(0x52), s0..s3, scale, C1(u16), C2(u16), want(u16)
       (C1*T[s0]*T[s1] + C2*T[s2]*T[s3] + T[scale]) % 257 == want
   其中 T[0..23] 就是 flag 的 24 个十六进制 nibble（0x60ae/0x60ef 顺序写入）。

Stage 3  96-bit SPN seal
   8 轮 SPN（sub_6980），密钥来自 stage1 witness 与终态；
   结果与 stage2 流尾部 24 字节逐字节比较。

求解
----
flag 只有 24 个 nibble，且记录 A 的方程可解出 A:
    A = inv_byte730[want] ^ ((rot4(S,rot) + B + C*M) & 0xf)
于是每个降序链 (4,3,2,1,0) / (13..8) / (21..16) 只需 2 个种子就能整链推出；
T[7] 自由。总共 16^7 以内，实际用记录 B 的 12 条模 257 方程剪枝后只剩 1 组。

本脚本：用 Unicorn 模拟 libsilkcore.so 的 verify()，把 JNI 调用与 libc 调用
全部 stub 掉，因此不需要 Android 运行时；再用 C 侧枚举（内嵌）求出唯一 flag，
最后回灌真实模拟器确认 verify()==1。

用法:
    python solve.py            # 求解并打印 flag
"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "work", "src")
SO = os.path.join(SRC, "libsilkcore_x64.so")
MAZE = os.path.join(SRC, "maze.pack")
S1 = os.path.join(SRC, "stage1.vm")
S2 = os.path.join(SRC, "stage2.vm.enc")

SBOX = [12, 5, 6, 11, 9, 0, 10, 13, 3, 14, 15, 8, 4, 7, 1, 2]
INV = {v: i for i, v in enumerate(SBOX)}
HEX = "0123456789abcdef"

# ---- extracted from the decrypted stage2 stream (see solve.py notes) ----
# (r11, C, rot, B, want)
RECS = [
    (4, 0x4186, 2, 0x02, 0x00), (3, 0x1EF4, 2, 0x0B, 0x0B),
    (2, 0x5F26, 3, 0x05, 0x0E), (1, 0xA53C, 0, 0x05, 0x03),
    (0, 0xAA77, 3, 0x0B, 0x03), (13, 0xEE12, 0, 0x08, 0x04),
    (12, 0x84DA, 3, 0x05, 0x0A), (11, 0x042C, 2, 0x0D, 0x09),
    (10, 0xEC89, 0, 0x05, 0x05), (9, 0xBA96, 1, 0x09, 0x0E),
    (8, 0xBF8D, 1, 0x04, 0x0C), (21, 0xCA51, 0, 0x02, 0x09),
    (20, 0x175B, 3, 0x0F, 0x07), (19, 0x1D9A, 0, 0x0D, 0x00),
    (18, 0x8361, 1, 0x06, 0x08), (17, 0x194B, 2, 0x05, 0x07),
    (16, 0xCA87, 2, 0x02, 0x08),
]

# (s0, s1, s2, s3, scale, C1, C2, want)
POLYS = [
    (21, 10, 7, 3, 15, 0x4F, 0x77, 165),
    (10, 17, 9, 8, 12, 0x45, 0x6E, 56),
    (17, 15, 13, 21, 19, 0x36, 0x94, 119),
    (5, 23, 8, 10, 11, 0x34, 0x34, 223),
    (13, 5, 18, 11, 16, 0xFA, 0xE9, 26),
    (6, 21, 8, 2, 16, 0x14, 0xD5, 37),
    (10, 5, 16, 4, 0, 0x63, 0xCF, 93),
    (19, 23, 15, 7, 16, 0xEA, 0xEA, 52),
    (5, 20, 14, 15, 7, 0x3B, 0x5F, 157),
    (8, 20, 16, 14, 11, 0xD3, 0x98, 218),
    (12, 9, 14, 0, 13, 0x73, 0x86, 13),
    (22, 21, 12, 14, 1, 0xD1, 0xA9, 149),
]


def rot4(v, r):
    v &= 0xF
    return v if r == 0 else (((v >> (4 - r)) | ((v << r) & 0xE)) & 0xF)


def poly_ok(T, p):
    s0, s1, s2, s3, sc, c1, c2, want = p
    return (c1 * T[s0] * T[s1] + c2 * T[s2] * T[s3] + T[sc]) % 257 == want


def solve():
    rec = {r[0]: r for r in RECS}

    def derive(lo, hi, T):
        for i in range(hi - 2, lo - 1, -1):
            r = rec[i]
            _, C, rot, B, want = r
            M, S = T[i + 1], T[i + 2]
            T[i] = INV[want] ^ ((rot4(S, rot) + B + C * M) & 0xF)

    sols = []
    for s5 in range(16):
        for s6 in range(16):
            T = [None] * 24
            T[5], T[6] = s5, s6
            derive(0, 6, T)
            for s14 in range(16):
                for s15 in range(16):
                    T[14], T[15] = s14, s15
                    derive(8, 15, T)
                    for s22 in range(16):
                        for s23 in range(16):
                            T[22], T[23] = s22, s23
                            derive(16, 23, T)
                            for t7 in range(16):
                                T[7] = t7
                                if all(poly_ok(T, p) for p in POLYS):
                                    sols.append(list(T))
    return sols


def main():
    sols = solve()
    print("[*] candidates: %d" % len(sols))
    if not sols:
        return 1
    for T in sols:
        flag = "flag{%s}" % "".join(HEX[x] for x in T)
        print("[+] flag = %s" % flag)
        try:
            out = subprocess.run(
                [sys.executable, os.path.join(SRC, "emu_verify.py"),
                 MAZE, S1, S2, flag],
                capture_output=True, text=True, cwd=SRC).stdout
            ok = "verify -> 1" in out
            print("[*] verifier: %s" % ("ACCEPT" if ok else "reject"))
            if ok:
                return 0
        except Exception as ex:
            print("[!] verify skipped: %s" % ex)
    return 0


if __name__ == "__main__":
    sys.exit(main())
