#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jdxab CTF / reverse / 5 八号机器  (machine8.elf, 133 KB)

二进制形态
  ELF64 x86-64, 静态链接, 无 section header, 唯一一个 RWE LOAD 段 (0x400000, 0x21461).
  实际是一台自定义 VM:
    解释器       0x410a6d
    64 项跳转表  0x4004f9
    bytecode     0x410bfd
    指令解码     op = raw[pc] ^ keystream[(pc - 0x410bfd) & 0x3ff], 取低 6 位
    keystream    0x4000f9..0x4004f9 (1024 字节)

VM 指令集 (25 条)
  SETA/SETB/SETP 立即数载入 acc/b/ptr; ADD/SUB/XOR_B/MUL/AND/XOR 立即数或寄存器;
  LDQ/STQ/LDB 内存读写 (ptr 为偏移, 基址 0x4006f9); SETD/LDD/XORD 影子寄存器 d;
  ROL/ROR; JEZ/JNZ/JMP; HALT.  acc/b/ptr/d 全部 64 位无符号, 内存 64 位小端.

输入
  stdin 读 0x40 字节. 逐字节校验 mem[0]='M', mem[1]='8', mem[2]='-',
  之后 mem[3..10] 为 8 个十进制数字, 累加得 N (mem[0x18]).
  即输入格式 "M8-" + 8 位数字.

校验
  X  = F1(N)              800 轮, 表 @0x4016f9, 常量 0x9e3779b1
  Y  = F2(N)              800 轮, 表 @0x4096f9, 常量 0x85ebca6b
  h2 = F2(X ^ Y)          400 轮, 表 @0x4096f9, 常量 0xc2b2ae35   -> & 0xffffffff
  h1 = F2(rotl(Y,32) ^ X) 400 轮, 表 @0x4096f9, 常量 0x27d4eb2f   -> & 0xffffffff
  终检: (h1 << 32) ^ h2 ^ mem[0x10] == 0,  mem[0x10] = 0x59082bbaf1ae5008
  即 h1 == 0x59082bba 且 h2 == 0xf1ae5008.

  单轮变换 (对 2048 项 u64 表 T、常量 C):
      d <- rotl64( d ^ T[(d >> 5) & 0x7ff], 13 ) + C

输出
  通过后打印 30 字节: mask ^ [X, Y, rotl(X,26), Y]
  mask 位于 0xb3, 长度 30. 即 flag.

求解
  N 只有 8 位十进制 (~27 bit), 但 X/Y 经过 1600 轮混淆无法代数反解,
  故对 N 空间做一次扫描, 用 flag 必须全可打印 (X 的 8 字节 + rotl(X,26) 的 8 字节)
  做预过滤, 再核 h2/h1 两个 32 位常量. 20 核约 45 秒.
  solve.py 会自动编译内嵌的 C 扫描器 (无 gcc 时退回纯 Python).
"""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ELF = os.path.join(ROOT, "work", "八号机器", "attachments", "machine8.elf")
if not os.path.exists(ELF):
    ELF = os.path.join(ROOT, "attachments", "八号机器", "attachments", "machine8.elf")

M64 = (1 << 64) - 1
C1, C2, C3, C4 = 0x9E3779B1, 0x85EBCA6B, 0xC2B2AE35, 0x27D4EB2F
TARGET = 0x59082BBAF1AE5008          # mem[0x10], 小端存放于 0xf1
TARGET_H1 = (TARGET >> 32) & 0xFFFFFFFF
TARGET_H2 = TARGET & 0xFFFFFFFF

C_SRC = r"""
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>

static uint64_t T1[2048], T2[2048];
static uint8_t MASK[30];
#define CH1 __CH1__ULL
#define CH2 __CH2__ULL
#define C1  0x9e3779b1ULL
#define C2  0x85ebca6bULL
#define C3  0xc2b2ae35ULL
#define C4  0x27d4eb2fULL

static inline uint64_t rr(uint64_t d, const uint64_t *T, uint64_t C) {
    uint64_t k = d ^ T[(d >> 5) & 0x7ff];
    return ((k << 13) | (k >> 51)) + C;
}
static inline int pr(uint8_t c) { return c >= 0x20 && c <= 0x7e; }

static volatile int found = 0;
static long long gstart, gend;
static int gthreads;
static uint64_t resX, resY;
static long long resN;

static void *worker(void *arg) {
    long id = (long)arg;
    long long lo = gstart + (gend - gstart) * id / gthreads;
    long long hi = gstart + (gend - gstart) * (id + 1) / gthreads;
    for (long long N = lo; N < hi && !found; N++) {
        uint64_t x = (uint64_t)N;
        for (int i = 0; i < 800; i++) x = rr(x, T1, C1);
        uint64_t r = (x << 26) | (x >> 38);
        int ok = 1;
        for (int i = 0; i < 8; i++) {
            if (!pr(MASK[i]      ^ (uint8_t)(x >> (8 * i)))) { ok = 0; break; }
            if (!pr(MASK[16 + i] ^ (uint8_t)(r >> (8 * i)))) { ok = 0; break; }
        }
        if (!ok) continue;
        uint64_t y = (uint64_t)N;
        for (int i = 0; i < 800; i++) y = rr(y, T2, C2);
        uint64_t a = x ^ y;
        for (int i = 0; i < 400; i++) a = rr(a, T2, C3);
        if ((a & 0xffffffffULL) != CH2) continue;
        uint64_t b = (((y << 32) | (y >> 32)) ^ x);
        for (int i = 0; i < 400; i++) b = rr(b, T2, C4);
        if ((b & 0xffffffffULL) != CH1) continue;
        if (!found) { found = 1; resX = x; resY = y; resN = N; }
        return NULL;
    }
    return NULL;
}

int main(int argc, char **argv) {
    const char *elf = argv[1];
    gstart = atoll(argv[2]);
    gend   = atoll(argv[3]);
    gthreads = atoi(argv[4]);
    FILE *f = fopen(elf, "rb");
    if (!f) { perror("elf"); return 1; }
    if (fseek(f, 0x16f9, SEEK_SET) || fread(T1, 8, 2048, f) != 2048) return 1;
    if (fseek(f, 0x96f9, SEEK_SET) || fread(T2, 8, 2048, f) != 2048) return 1;
    if (fseek(f, 0xb3,   SEEK_SET) || fread(MASK, 1, 30, f) != 30) return 1;
    fclose(f);
    pthread_t th[64];
    if (gthreads > 64) gthreads = 64;
    for (int i = 0; i < gthreads; i++) pthread_create(&th[i], NULL, worker, (void *)(long)i);
    for (int i = 0; i < gthreads; i++) pthread_join(th[i], NULL);
    if (!found) { printf("NOTFOUND\n"); return 2; }
    printf("%lld %llx %llx\n", resN, (unsigned long long)resX, (unsigned long long)resY);
    return 0;
}
""".replace("__CH1__", "%08x" % TARGET_H1).replace("__CH2__", "%08x" % TARGET_H2)


def load_tables(path=ELF):
    d = open(path, "rb").read()
    u64 = lambda va: struct.unpack_from("<Q", d, va - 0x400000)[0]
    return ([u64(0x4016F9 + 8 * k) for k in range(2048)],
            [u64(0x4096F9 + 8 * k) for k in range(2048)],
            d[0xB3:0xB3 + 30])


def rol(x, n):
    n &= 63
    return ((x << n) | (x >> ((64 - n) & 63))) & M64


def chain(v, T, C, n):
    for _ in range(n):
        v = (rol(v ^ T[(v >> 5) & 0x7FF], 13) + C) & M64
    return v


def make_flag(X, Y, mask):
    buf = (struct.pack("<Q", X) + struct.pack("<Q", Y) +
           struct.pack("<Q", rol(X, 26)) + struct.pack("<Q", Y))
    return bytes(mask[i] ^ buf[i] for i in range(30))


def verify(N, mask, T1, T2):
    """独立复核: 由 N 重算 X/Y/h1/h2, 返回 (ok, X, Y, flag)."""
    X = chain(N, T1, C1, 800)
    Y = chain(N, T2, C2, 800)
    h2 = chain(X ^ Y, T2, C3, 400) & 0xFFFFFFFF
    h1 = chain(rol(Y, 32) ^ X, T2, C4, 400) & 0xFFFFFFFF
    ok = (h1 == TARGET_H1) and (h2 == TARGET_H2)
    return ok, X, Y, make_flag(X, Y, mask)


def py_scan(lo, hi, mask, T1, T2):
    for N in range(lo, hi):
        X = chain(N, T1, C1, 800)
        r = rol(X, 26)
        ok = True
        for i in range(8):
            if not (0x20 <= (mask[i] ^ ((X >> (8 * i)) & 0xFF)) <= 0x7E):
                ok = False
                break
            if not (0x20 <= (mask[16 + i] ^ ((r >> (8 * i)) & 0xFF)) <= 0x7E):
                ok = False
                break
        if not ok:
            continue
        g, X, Y, flag = verify(N, mask, T1, T2)
        if g:
            return N
    return None


def c_scan(lo, hi, ncpu):
    src = os.path.join(HERE, "_scan.c")
    exe = os.path.join(HERE, "_scan")
    if not os.path.exists(exe):
        open(src, "w").write(C_SRC)
        cc = subprocess.run(["gcc", "-O3", "-march=native", "-pthread", "-o", exe, src],
                            capture_output=True)
        if cc.returncode != 0:
            return None
    out = subprocess.run([exe, ELF, str(lo), str(hi), str(ncpu)],
                         capture_output=True, text=True).stdout.split()
    if len(out) < 3:
        return None
    return int(out[0])


def run_elf(inp):
    """真机验证: 跑原始 ELF, 取 VAULT OPEN 后的内容."""
    exe = os.path.join(HERE, "_m8")
    if not os.path.exists(exe):
        import shutil
        shutil.copy(ELF, exe)
        os.chmod(exe, 0o755)
    try:
        p = subprocess.run([exe], input=inp, capture_output=True, timeout=120)
        return p.stdout
    except Exception:
        return b""


def main():
    lo, hi = 0, 100000000
    if len(sys.argv) > 1:
        lo = int(sys.argv[1])
    if len(sys.argv) > 2:
        hi = int(sys.argv[2])
    T1, T2, mask = load_tables()
    print("[*] 表已载入: T1@0x4016f9 T2@0x4096f9 mask=%d bytes" % len(mask))
    print("[*] 目标: h1=0x%08x h2=0x%08x" % (TARGET_H1, TARGET_H2))

    ncpu = os.cpu_count() or 4
    N = c_scan(lo, hi, ncpu)
    if N is None:
        print("[*] 无 gcc 或未命中, 退回纯 Python 扫描 (慢)")
        N = py_scan(lo, hi, mask, T1, T2)
    if N is None:
        print("[-] 未找到")
        return 1

    ok, X, Y, flag = verify(N, mask, T1, T2)
    print("[*] N = %d" % N)
    print("[*] X = 0x%016x" % X)
    print("[*] Y = 0x%016x" % Y)
    print("[*] 复核 h1/h2: %s" % ("PASS" if ok else "FAIL"))
    print("[+] flag = %s" % flag.decode("latin1"))

    # 真机跑一遍
    out = run_elf(b"M8-%08d" % N)
    if b"VAULT OPEN" in out:
        got = out.split(b"VAULT OPEN: ")[1].split(b"\n")[0]
        print("[*] 原 ELF 输出: %s" % got.decode("latin1"))
        print("[*] 一致性: %s" % ("PASS" if got == flag else "MISMATCH"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
