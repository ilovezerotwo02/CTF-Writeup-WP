#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量模拟 exlayer.dll 的 300 个 case 函数，判定每个网格格子是 PASS / FAIL / HOME"""
import os, struct, sys
from capstone import *
from capstone.x86 import *

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(BASE, "exlayer.dll"), "rb").read()
IB = 0x69640000
# .text  RVA 0x1000 -> file 0x400 ; .rdata RVA 0x8000 -> file 0x6400
TEXT_OFF, TEXT_RVA = 0x400, 0x1000
RD_OFF, RD_RVA = 0x6400, 0x8000

TAB = RD_OFF + (0x8060 - RD_RVA)
cases = [struct.unpack_from("<I", d, TAB + 4*i)[0] for i in range(300)]
print("case addrs: first 6 =", [hex(c) for c in cases[:6]], " last 3 =", [hex(c) for c in cases[-3:]])

md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True

B030, B034, B02C, B020, B024, B028 = (IB + x for x in (0xb030, 0xb034, 0xb02c, 0xb020, 0xb024, 0xb028))

def rva2off(va):
    r = va - IB
    return TEXT_OFF + (r - TEXT_RVA)

def imm(op):
    return op.imm & 0xffffffff

def sim(case_va, row, col):
    """mini x86 解释器：返回 (result, error, success, path)"""
    off = rva2off(case_va)
    code = d[off:off + 0x100]
    ins = list(md.disasm(code, case_va))
    reg = {"eax": row, "ebx": col, "ecx": 0, "edx": 0, "esi": 0, "edi": 0}
    fl = {"ZF": 0, "CF": 0, "SF": 0, "OF": 0}
    mem = {B030: 0, B034: 0, B02C: 0, B020: 0, B024: 0, B028: 1}
    pc = case_va
    steps = 0
    byaddr = {i.address: i for i in ins}
    while steps < 60:
        steps += 1
        i = byaddr.get(pc)
        if i is None: return ("?", mem[B030], mem[B034], mem[B02C], "no-insn")
        m, ops = i.mnemonic, i.operands
        nxt = pc + i.size
        def rv(op):
            if op.type == X86_OP_REG: return reg.get(i.reg_name(op.reg), 0)
            if op.type == X86_OP_IMM: return imm(op)
            if op.type == X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0:
                return mem.get(op.mem.disp & 0xffffffff, 0)
            return 0
        def setflags_sub(a, b, res):
            fl["ZF"] = 1 if (res & 0xffffffff) == 0 else 0
            fl["CF"] = 1 if (a & 0xffffffff) < (b & 0xffffffff) else 0
            fl["SF"] = 1 if (res & 0x80000000) else 0
            fl["OF"] = 0
        if m == "mov" and len(ops) == 2:
            o0, o1 = ops
            if o0.type == X86_OP_REG:
                reg[i.reg_name(o0.reg)] = rv(o1)
            elif o0.type == X86_OP_MEM and o0.mem.base == 0 and o0.mem.index == 0 and o1.type == X86_OP_IMM:
                mem[o0.mem.disp & 0xffffffff] = imm(o1)
        elif m == "xor" and len(ops) == 2 and ops[0].type == X86_OP_REG:
            a, b = rv(ops[0]), rv(ops[1]); r = (a ^ b) & 0xffffffff
            reg[i.reg_name(ops[0].reg)] = r
            fl["ZF"] = 1 if r == 0 else 0; fl["CF"] = 0; fl["SF"] = 1 if r & 0x80000000 else 0; fl["OF"] = 0
        elif m in ("test", "cmp") and len(ops) == 2:
            a, b = rv(ops[0]), rv(ops[1])
            if m == "test":
                r = (a & b) & 0xffffffff
                fl["ZF"] = 1 if r == 0 else 0; fl["CF"] = 0
                fl["SF"] = 1 if r & 0x80000000 else 0; fl["OF"] = 0
            else:
                setflags_sub(a, b, (a - b) & 0xffffffff)
        elif m in ("sub", "add") and len(ops) == 2 and ops[0].type == X86_OP_REG:
            a, b = rv(ops[0]), rv(ops[1])
            r = (a - b if m == "sub" else a + b) & 0xffffffff
            reg[i.reg_name(ops[0].reg)] = r
            setflags_sub(a, b, r)
        elif m == "clc": fl["CF"] = 0
        elif m == "stc": fl["CF"] = 1
        elif m == "cmc": fl["CF"] ^= 1
        elif m == "ret":
            return ("ret", mem[B030], mem[B034], mem[B02C], f"steps={steps}")
        elif m == "jmp":
            nxt = imm(ops[0])
        elif m.startswith("j") and len(ops) == 1:
            t = imm(ops[0]); taken = False
            zf, cf, sf, of = fl["ZF"], fl["CF"], fl["SF"], fl["OF"]
            if   m in ("je", "jz"): taken = zf == 1
            elif m in ("jne", "jnz"): taken = zf == 0
            elif m in ("jb", "jc", "jnae"): taken = cf == 1
            elif m in ("jae", "jnb", "jnc"): taken = cf == 0
            elif m == "ja": taken = (cf == 0 and zf == 0)
            elif m == "jbe": taken = (cf == 1 or zf == 1)
            elif m == "jg": taken = (zf == 0 and sf == of)
            elif m == "jge": taken = (sf == of)
            elif m == "jl": taken = (sf != of)
            elif m == "jle": taken = (zf == 1 or sf != of)
            elif m == "js": taken = sf == 1
            elif m == "jns": taken = sf == 0
            elif m == "jo": taken = of == 1
            elif m == "jno": taken = of == 0
            if taken: nxt = t
        pc = nxt
    return ("timeout", mem[B030], mem[B034], mem[B02C], "steps>60")

# ---- classify all 300 cases ----
grid = []
for i, va in enumerate(cases):
    row, col = divmod(i, 20)
    r = sim(va, row, col)
    grid.append(r)

from collections import Counter
print("\nclassification:", Counter((x[0], x[1], x[2], x[3]) for x in grid).most_common(10))

PASS = [(i, x) for i, x in enumerate(grid) if x[2] == 0 and x[3] == 0]   # no error, no success
FAIL = [(i, x) for i, x in enumerate(grid) if x[2] == 1]
HOME = [(i, x) for i, x in enumerate(grid) if x[3] != 0]
print(f"PASS(no error) = {len(PASS)}, FAIL = {len(FAIL)}, HOME(success set) = {len(HOME)}")
print("HOME cases:", [(i, divmod(i, 20), x) for i, x in HOME])

# print 15x20 map: '.' = pass, '#' = fail, 'H' = home, 'S' = start
start_idx = None
# start condition: ebx(col)==16, eax(row)==2 -> idx = 16 + 20*2 = 56
start_idx = 16 + 20 * 2
print("\n===== 20x15 grid (row 0..14, col 0..19) =====")
print("    " + "".join(str(c // 10 or " ") for c in range(20)))
print("    " + "".join(str(c % 10) for c in range(20)))
for row in range(15):
    line = ""
    for col in range(20):
        i = col + 20 * row
        _, res, err, suc, _ = grid[i]
        if i == start_idx: ch = "S"
        elif suc: ch = "H"
        elif err: ch = "#"
        else: ch = "."
        line += ch
    print(f" {row:2d} {line}")
