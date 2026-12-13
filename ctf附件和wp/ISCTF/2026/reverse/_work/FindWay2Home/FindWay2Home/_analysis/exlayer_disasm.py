#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逆向 exlayer.dll：PE 信息 / .rdata 数据 / 导出函数反汇编 / 数据 xref"""
import os, struct, sys
from capstone import *
from capstone.x86 import *

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(BASE, "exlayer.dll")
d = open(PATH, "rb").read()
e = struct.unpack_from("<I", d, 0x3c)[0]
coff = e + 4
machine, nsec, _, _, _, optsz, _ = struct.unpack_from("<HHIIIHH", d, coff)
opt = coff + 20
imagebase = struct.unpack_from("<I", d, opt + 28)[0]
secoff = opt + optsz
sections = []
for i in range(nsec):
    o = secoff + 40 * i
    name = d[o:o+8].rstrip(b"\x00").decode("latin1")
    vsz, va, rsz, raw = struct.unpack_from("<IIII", d, o+8)
    sections.append((name, va, vsz, raw, rsz))
print(f"ImageBase=0x{imagebase:08x}  file=0x{len(d):x}")
for s in sections:
    print(f"  {s[0]:8s} VA=0x{s[1]:08x} VSZ=0x{s[2]:x} RAW=0x{s[3]:x} RSZ=0x{s[4]:x}")

def rva2off(rva):
    for (n, va, vsz, raw, rsz) in sections:
        if va <= rva < va + max(vsz, rsz):
            return raw + (rva - va)
    return None

# ---- .rdata hex dump ----
rd = next(s for s in sections if s[0] == ".rdata")
print("\n===== .rdata dump (RVA 0x%x .. 0x%x) =====" % (rd[1], rd[1]+rd[2]))
for i in range(rd[3], rd[3] + rd[4], 16):
    rva = rd[1] + (i - rd[3])
    chunk = d[i:i+16]
    asc = "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)
    print(f"  {rva:04x} (VA 0x{imagebase+rva:08x}): {chunk.hex(' '):<47s}  {asc}")

# ---- disassemble exported funcs ----
text = next(s for s in sections if s[0] == ".text")
code = d[text[3]:text[3]+text[4]]
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True
insns = list(md.disasm(code, imagebase + text[1]))

# collect .rdata/.bss/.data addresses referenced
def sec_of(va):
    for (n, rv, vsz, raw, rsz) in sections:
        if rv <= va - imagebase < rv + max(vsz, rsz):
            return n
    return "?"

if len(sys.argv) > 2:
    lo = imagebase + int(sys.argv[1], 16)
    hi = imagebase + int(sys.argv[2], 16)
else:
    lo = imagebase + 0x61c0
    hi = imagebase + 0x6420
print(f"\n===== disasm 0x{lo-imagebase:x}..0x{hi-imagebase:x} =====")
for ins in insns:
    if lo <= ins.address <= hi:
        ann = ""
        for op in ins.operands:
            v = None
            if op.type == X86_OP_IMM: v = op.imm & 0xffffffff
            elif op.type == X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0:
                v = op.mem.disp & 0xffffffff
            if v and sec_of(v) not in ("?",):
                ann += f"  ; ->0x{v:08x} [{sec_of(v)} rva 0x{v-imagebase:x}]"
        print(f"  0x{ins.address:08x} (rva 0x{ins.address-imagebase:04x}): {ins.bytes.hex():<20s} {ins.mnemonic:<8s} {ins.op_str}{ann}")
