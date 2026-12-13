#!/usr/bin/env python3
import struct, sys

RECF = "/home/zerotwo/isctf4/ezpwn/x/session.vmb"

DISP = bytes([
189,227,179,221,124,81,34,203,140,109,70,55,126,87,195,84,
78,147,110,133,193,62,215,59,22,216,255,32,12,135,207,146,
181,103,149,107,159,113,183,226,233,176,201,28,241,92,30,23,
54,106,218,123,20,246,200,254,231,25,165,235,223,31,240,121,
245,16,237,214,166,19,247,17,222,239,230,192,82,1,26,97,
138,161,142,79,42,66,2,13,160,122,118,180,50,137,210,191,
108,53,206,143,130,77,14,60,98,243,6,211,86,158,90,213,
162,37,134,112,184,102,182,4,229,187,236,114,88,128,94,164,
169,172,69,234,45,125,96,212,217,196,252,3,155,9,205,29,
117,27,95,35,8,156,10,194,73,43,132,44,167,52,148,24,
244,238,18,65,5,80,71,120,33,11,104,75,0,99,68,150,
61,157,153,72,228,83,51,56,151,21,174,63,251,232,178,101,
198,253,209,91,185,39,105,93,100,177,119,67,188,152,46,186,
48,7,220,141,199,76,131,116,219,208,250,47,173,242,127,38,
144,224,175,197,64,57,154,49,190,202,168,115,85,225,171,41,
163,40,111,15,89,136,249,170,204,145,129,58,74,36,248,139,
])

NAMES = {0:"nop",1:"mov",2:"ldi",3:"addi",4:"ld32",5:"st32",6:"ldb",7:"stb",
         8:"add",9:"sub",10:"xor",11:"shl",12:"shr",13:"mul",14:"and",
         15:"cmpeq",16:"je",17:"jne",18:"jmp",19:"putc",20:"halt",21:"shlv",22:"shrv"}

def u32(d,o): return struct.unpack_from("<I",d,o)[0]

def dis(code, start=0, end=None, out=sys.stdout):
    if end is None: end = len(code)
    pc = start
    while pc < end:
        a = pc; raw = code[pc]; pc += 1; op = DISP[raw]
        def b():
            nonlocal pc
            v = code[pc]; pc += 1; return v
        def w():
            nonlocal pc
            v = u32(code, pc); pc += 4; return v
        if op in (0,20): s = NAMES[op]
        elif op == 1: s = "mov   r%d, r%d" % (b()&7, b()&7)
        elif op == 2: s = "ldi   r%d, 0x%x" % (b()&7, w())
        elif op == 3: r1=b()&7; r2=b()&7; s = "addi  r%d, r%d, 0x%x" % (r1,r2,w())
        elif op in (4,): s = "ld32  r%d, [r%d]" % (b()&7, b()&7)
        elif op in (5,): s = "st32  [r%d], r%d" % (b()&7, b()&7)
        elif op in (6,): s = "ldb   r%d, [r%d]" % (b()&7, b()&7)
        elif op in (7,): s = "stb   [r%d], r%d" % (b()&7, b()&7)
        elif op in (8,9,10,14,15): s = "%-5s r%d, r%d" % (NAMES[op], b()&7, b()&7)
        elif op == 11: s = "shl   r%d, %d" % (b()&7, b())          # count is LITERAL
        elif op == 12: s = "shr   r%d, %d" % (b()&7, b())          # count is LITERAL
        elif op == 13: s = "mul   r%d, %d" % (b()&7, b())          # factor is LITERAL
        elif op in (16,17,18): s = "%-5s 0x%04x" % (NAMES[op], w())
        elif op == 19: s = "putc  r%d" % (b()&7)
        elif op in (21,22): s = "%-5s r%d, r%d" % (NAMES[op], b()&7, b()&7)
        else: s = "ILLEGAL raw=0x%02x op=%d" % (raw, op); print("%04x: %s" % (a,s), file=out); return
        print("%04x: %s" % (a, s), file=out)

if __name__ == "__main__":
    d = open(RECF,'rb').read()
    code = d[0x20:0x20+u32(d,8)]
    dis(code, 0, u32(d,8))
