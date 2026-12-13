#!/usr/bin/env python3
"""
EREBOS 独立求解脚本 —— 从 target.bin 逆推 ticket 并获取 flag。
方法：用 Unicorn 模拟 loom 的 KDF + SPN，导出上下文查表，
     将 SPN 分解为 18 层 GF(2^8) 仿射 + 16 层 S-box，逐层求逆。
依赖：pyelftools, unicorn  (pip install pyelftools unicorn)
"""
import struct, time, sys, subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64
from unicorn.x86_const import *

BASE = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
CTX = 0x4080c0          # KDF 输出上下文基址
STACK_BASE = 0x11fff08  # 模拟栈顶
RET_ADDR = 0x4000000    # 返回地址哨兵

# ── Unicorn 模拟器封装 ──────────────────────────────────────────────
class LoomEmu:
    def __init__(self):
        self.u = Uc(UC_ARCH_X86, UC_MODE_64)
        self.u.mem_map(0x400000, 0x200000)   # 代码 + 数据 + BSS
        self.u.mem_map(0x1000000, 0x200000)  # KDF 栈
        self.u.mem_map(0x2000000, 0x100000)  # 参数区
        with (BASE / 'loom').open('rb') as f:
            for seg in ELFFile(f).iter_segments():
                if seg['p_type'] == 'PT_LOAD':
                    self.u.mem_write(seg['p_vaddr'], seg.data())

    def call(self, pc, *args):
        """调用 loom 内部函数（pc = 虚拟地址，args = rdi..r9）"""
        self.u.reg_write(UC_X86_REG_RSP, STACK_BASE)
        self.u.mem_write(STACK_BASE, struct.pack('<Q', RET_ADDR))
        regs = [UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RDX,
                UC_X86_REG_RCX, UC_X86_REG_R8, UC_X86_REG_R9]
        for r, a in zip(regs, args):
            self.u.reg_write(r, a)
        self.u.emu_start(pc, RET_ADDR)
        return self.u.reg_read(UC_X86_REG_RAX)

    def build_ctx(self, ticket: bytes) -> bytes:
        """执行 KDF（0x402e80），返回 0x108090 字节上下文"""
        self.u.mem_write(0x2000000, ticket)
        self.call(0x402e80, CTX, 0x2000000)
        return bytes(self.u.mem_read(CTX, 0x108090))

    def run_spn(self, ticket: bytes):
        """执行 SPN（0x403ca0），返回 (32 字节输出, 0x440 字节轨迹)"""
        self.u.mem_write(0x2000000, ticket)
        self.call(0x403ca0, CTX, 0x2000000, 0x2001000, 0x2002000)
        return (bytes(self.u.mem_read(0x2001000, 32)),
                bytes(self.u.mem_read(0x2002000, 0x440)))

# ── GF(2^8) 工具 ────────────────────────────────────────────────────
def gf_mul(a, b, table):
    """查表 GF(2^8) 乘法"""
    return table[(a << 8) | b]

def invert_table(t):
    assert sorted(t) == list(range(256)), "不是置换表"
    inv = [0] * 256
    for i, v in enumerate(t):
        inv[v] = i
    return bytes(inv)

# ── 仿射层（正向 / 逆向）────────────────────────────────────────────
def affine_forward(ctx, layer, x):
    """y[i] = encode[i][ b[i] XOR Σ gf(M[i][j], x[j]) ]"""
    rp = ctx[0x94c40 + layer*32 : 0x94c40 + (layer+1)*32]
    cp = ctx[0x94e80 + layer*32 : 0x94e80 + (layer+1)*32]
    mat = [[ctx[0x10000 + (layer*32 + rp[i])*32 + cp[j]] for j in range(32)]
           for i in range(32)]
    const = [ctx[0x14800 + layer*32 + rp[i]] for i in range(32)]
    tabs = [ctx[0x95550 + (layer*32 + i)*256 : 0x95550 + (layer*32 + i + 1)*256]
            for i in range(32)]
    out = []
    for i in range(32):
        v = const[i]
        for j in range(32):
            v ^= gf_mul(mat[i][j], x[j], ctx)
        out.append(tabs[i][v])
    return bytes(out)

def affine_inverse(ctx, layer, x):
    """先查逆编码表，再 GF(2^8) 高斯消元解线性方程"""
    rp = ctx[0x94c40 + layer*32 : 0x94c40 + (layer+1)*32]
    cp = ctx[0x94e80 + layer*32 : 0x94e80 + (layer+1)*32]
    mat = [[ctx[0x10000 + (layer*32 + rp[i])*32 + cp[j]] for j in range(32)]
           for i in range(32)]
    const = [ctx[0x14800 + layer*32 + rp[i]] for i in range(32)]
    tabs = [ctx[0x95550 + (layer*32 + i)*256 : 0x95550 + (layer*32 + i + 1)*256]
            for i in range(32)]
    # 右端项：逆编码后减去常量
    rhs = [invert_table(tabs[i])[x[i]] ^ const[i] for i in range(32)]
    # 增广矩阵 [M | rhs]
    aug = [row + [v] for row, v in zip(mat, rhs)]
    # GF(2^8) 高斯消元
    for col in range(32):
        piv = next(r for r in range(col, 32) if aug[r][col])
        aug[col], aug[piv] = aug[piv], aug[col]
        inv_diag = next(k for k in range(1, 256)
                        if gf_mul(aug[col][col], k, ctx) == 1)
        aug[col] = [gf_mul(v, inv_diag, ctx) for v in aug[col]]
        for r in range(32):
            if r != col and aug[r][col]:
                f = aug[r][col]
                aug[r] = [a ^ gf_mul(f, b, ctx)
                          for a, b in zip(aug[r], aug[col])]
    return bytes(row[-1] for row in aug)

# ── S-box 层（正向 / 逆向）──────────────────────────────────────────
def sbox_forward(ctx, layer, x):
    out = bytearray(32)
    for i in range(32):
        idx = layer * 32 + i
        src = ctx[0x94a40 + idx]
        a, b = ctx[0x950c0 + idx], ctx[0x952c0 + idx]
        bank = ctx[0x954c0 + layer]
        tab = ctx[0x14a40 + ((layer*4 + bank)*32 + i)*256 :
                 0x14a40 + ((layer*4 + bank)*32 + i + 1)*256]
        out[i] = tab[(a * x[src] + b) & 0xFF]
    return bytes(out)

def sbox_inverse(ctx, layer, x):
    out = bytearray(32)
    for i in range(32):
        idx = layer * 32 + i
        src = ctx[0x94a40 + idx]
        a, b = ctx[0x950c0 + idx], ctx[0x952c0 + idx]
        bank = ctx[0x954c0 + layer]
        tab = ctx[0x14a40 + ((layer*4 + bank)*32 + i)*256 :
                 0x14a40 + ((layer*4 + bank)*32 + i + 1)*256]
        # 枚举完整映射后求逆
        mapping = bytes(tab[(a * v + b) & 0xFF] for v in range(256))
        out[src] = invert_table(mapping)[x[i]]
    return bytes(out)

# ── 整体变换（正向 / 逆向）──────────────────────────────────────────
# 层序：A0 → A1 → S0 → A2 → S1 → … → A16 → S15 → A17
def spn_forward(ctx, x):
    for r in range(18):
        x = affine_forward(ctx, r, x)
        if 1 <= r <= 16:
            x = sbox_forward(ctx, r - 1, x)
    return x

def spn_inverse(ctx, y):
    y = affine_inverse(ctx, 17, y)
    for r in range(16, 0, -1):
        y = sbox_inverse(ctx, r - 1, y)
        y = affine_inverse(ctx, r, y)
    return affine_inverse(ctx, 0, y)

# ── 主流程 ─────────────────────────────────────────────────────────
if __name__ == '__main__':
    loom = LoomEmu()
    # 1) 用全零 ticket 生成上下文（查表数据）
    ctx = loom.build_ctx(bytes(32))
    print(f'[*] 上下文已生成 ({len(ctx)} 字节)')

    # 2) 验证算法：比对 34 份中间状态
    _, trace = loom.run_spn(bytes(32))
    state = bytes(32)
    n = 0
    for r in range(18):
        state = affine_forward(ctx, r, state)
        assert state == trace[n*32:(n+1)*32], f'仿射层 A{r} 不匹配'
        n += 1
        if 1 <= r <= 16:
            state = sbox_forward(ctx, r - 1, state)
            assert state == trace[n*32:(n+1)*32], f'S-box 层 S{r-1} 不匹配'
            n += 1
    print(f'[+] 34 份中间状态全部匹配，算法验证通过')

    # 3) 从 target.bin 逆推 ticket
    target = (BASE / 'target.bin').read_bytes()
    ticket = spn_inverse(ctx, target)
    print(f'[+] 逆推 ticket: {ticket.hex()}')

    # 4) 正向验证
    assert spn_forward(ctx, ticket) == target, '正向变换不匹配'
    print(f'[+] 正向变换验证通过')

    # 5) 用原程序运行
    p = subprocess.run([str(BASE / 'loom'), ticket.hex()],
                       cwd=BASE, capture_output=True, text=True)
    print(f'\n[原程序输出]')
    print(p.stdout, end='')
    print(f'退出码: {p.returncode}')
