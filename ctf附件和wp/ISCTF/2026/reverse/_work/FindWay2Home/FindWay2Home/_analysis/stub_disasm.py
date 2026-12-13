#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逆向 RGSS103J.dll stub：宽字符串扫描 + 字符串 xref 定位 + 指定函数反汇编"""
import os, struct, sys, re
from capstone import *
from capstone.x86 import *

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(BASE, "RGSS103J.dll")
d = open(PATH, "rb").read()

e_lfanew = struct.unpack_from("<I", d, 0x3c)[0]
coff = e_lfanew + 4
machine, nsec, _, _, _, optsz, chars = struct.unpack_from("<HHIIIHH", d, coff)
opt = coff + 20
imagebase = struct.unpack_from("<I", d, opt + 28)[0]
secoff = opt + optsz
sections = []
for i in range(nsec):
    o = secoff + 40 * i
    name = d[o:o+8].rstrip(b"\x00").decode("latin1")
    vsz, va, rsz, raw = struct.unpack_from("<IIII", d, o+8)
    sections.append((name, va, vsz, raw, rsz))
print(f"ImageBase = 0x{imagebase:08x}")
for s in sections:
    print(f"  {s[0]:8s} VA=0x{s[1]:08x} VSZ=0x{s[2]:x} RAW=0x{s[3]:x} RSZ=0x{s[4]:x}")

def rva2off(rva):
    for (name, va, vsz, raw, rsz) in sections:
        if va <= rva < va + max(vsz, rsz):
            return raw + (rva - va)
    return None

def off2rva(off):
    for (name, va, vsz, raw, rsz) in sections:
        if raw <= off < raw + rsz:
            return va + (off - raw)
    return None

# ---- collect ASCII & UTF16 strings in .rdata ----
rdata = next(s for s in sections if s[0] == ".rdata")
rva0, raw0, rsz0 = rdata[1], rdata[3], rdata[4]
buf = d[raw0:raw0+rsz0]
strs = {}  # rva -> (kind, text)
# ascii
for m in re.finditer(rb"[ -~]{3,}\x00", buf):
    s = m.group()[:-1]
    strs[rva0 + m.start()] = ("A", s.decode("latin1"))
# utf16le
for m in re.finditer(rb"(?:[\x20-\x7e]\x00){3,}\x00\x00", buf):
    s = m.group()[:-2].decode("utf-16le")
    strs[rva0 + m.start()] = ("W", s)

KEY_KW = ["EXRGSS", "RGSSAD", "AES", "Chaining", "prepare", "build", "runtime", "hook", "bcrypt",
          "entry", "payload", "archive", "decrypt", "invalid", "failed", "mmio", "virtual", "trace",
          "Key", "IV", "CBC", "ECB", "CFB", "Microsoft", "Primitive", "ObjectLength"]
print("\n===== interesting strings (RVA / VA / text) =====")
for rva in sorted(strs):
    kind, txt = strs[rva]
    if any(k.lower() in txt.lower() for k in KEY_KW) or kind == "W":
        print(f"  0x{rva:04x} VA=0x{imagebase+rva:08x} [{kind}] {txt!r}")

# ---- disassemble .text, find xrefs ----
text = next(s for s in sections if s[0] == ".text")
tva, traw, trsz = text[1], text[3], text[4]
code = d[traw:traw+trsz]
md = Cs(CS_ARCH_X86, CS_MODE_32)
md.detail = True

# build set of string VAs
sva = {imagebase + rva: (rva, kind, txt) for rva, (kind, txt) in strs.items()}

xrefs = {}   # insn_addr -> list of (rva, text)
insns = list(md.disasm(code, imagebase + tva))
for ins in insns:
    hits = []
    for op in ins.operands:
        val = None
        if op.type == X86_OP_IMM:
            val = op.imm & 0xffffffff
        elif op.type == X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0:
            val = op.mem.disp & 0xffffffff
        if val in sva:
            rva, kind, txt = sva[val]
            hits.append((rva, txt))
    # also raw imm32 anywhere in bytes (for mov [ebp+x], imm32)
    if ins.size >= 5:
        for k in range(1, ins.size - 3):
            v = struct.unpack_from("<I", ins.bytes, k)[0]
            if v in sva and (v, sva[v][2]) not in [(h[0]+imagebase, h[1]) for h in hits]:
                rva, kind, txt = sva[v]
                hits.append((rva, txt))
    if hits:
        xrefs[ins.address] = hits

print("\n===== string xrefs (insn VA -> strings) =====")
for a in sorted(xrefs):
    print(f"  0x{a:08x} (rva 0x{a-imagebase:04x}): " + " | ".join(f"0x{r:04x}:{t[:60]!r}" for r, t in xrefs[a]))

def dump_range(lo, hi, label=""):
    print(f"\n===== disasm {label} RVA 0x{lo-imagebase:04x}..0x{hi-imagebase:04x} =====")
    for ins in insns:
        if lo <= ins.address <= hi:
            extra = ""
            if ins.address in xrefs:
                extra = "  ; " + " | ".join(t[:70] for r, t in xrefs[ins.address])
            print(f"  0x{ins.address:08x} (rva 0x{ins.address-imagebase:04x}): {ins.bytes.hex():<22s} {ins.mnemonic:<8s} {ins.op_str}{extra}")

if len(sys.argv) > 3 and sys.argv[1] == "range":
    dump_range(imagebase + int(sys.argv[2], 16), imagebase + int(sys.argv[3], 16), sys.argv[4] if len(sys.argv) > 4 else "")
    sys.exit(0)

# ---- dump functions around interesting xrefs ----
if len(sys.argv) > 1 and sys.argv[1] == "dump":
    targets = [a for a in xrefs if any(k in t.lower() for r, t in xrefs[a] for k in
              ["prepare", "build", "decrypt", "aes", "chaining", "bcrypt", "exrgss", "rgssad", "payload", "entry"])]
    # group into function windows
    seen = set()
    for a in targets:
        lo = a - 0x180
        hi = a + 0x200
        key = (lo // 0x80)
        if key in seen: continue
        seen.add(key)
        print(f"\n----- disasm around 0x{a:08x} -----")
        for ins in insns:
            if lo <= ins.address <= hi:
                extra = ""
                if ins.address in xrefs:
                    extra = "  ; " + " | ".join(t[:50] for r, t in xrefs[ins.address])
                print(f"  0x{ins.address:08x}: {ins.bytes.hex():<24s} {ins.mnemonic:<8s} {ins.op_str}{extra}")
