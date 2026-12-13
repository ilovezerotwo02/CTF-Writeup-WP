#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Faithful re-implementation of the vmd VM (semantics taken from objdump of vmd 0x4013b2..0x401860)
import sys, struct

DISP = bytes([
189,227,179,221,124,81,34,203,140,109,70,55,126,87,195,84,78,147,110,133,193,62,215,59,22,216,255,32,12,135,207,146,181,103,149,107,159,113,183,226,233,176,201,28,241,92,30,23,54,106,218,123,20,246,200,254,231,25,165,235,223,31,240,121,245,16,237,214,166,19,247,17,222,239,230,192,82,1,26,97,138,161,142,79,42,66,2,13,160,122,118,180,50,137,210,191,108,53,206,143,130,77,14,60,98,243,6,211,86,158,90,213,162,37,134,112,184,102,182,4,229,187,236,114,88,128,94,164,169,172,69,234,45,125,96,212,217,196,252,3,155,9,205,29,117,27,95,35,8,156,10,194,73,43,132,44,167,52,148,24,244,238,18,65,5,80,71,120,33,11,104,75,0,99,68,150,61,157,153,72,228,83,51,56,151,21,174,63,251,232,178,101,198,253,209,91,185,39,105,93,100,177,119,67,188,152,46,186,48,7,220,141,199,76,131,116,219,208,250,47,173,242,127,38,144,224,175,197,64,57,154,49,190,202,168,115,85,225,171,41,163,40,111,15,89,136,249,170,204,145,129,58,74,36,248,139])

M32 = 0xffffffff

class VM:
    def __init__(self, code, key, entry=0):
        self.mem = bytearray(0x10000)
        self.mem[0:len(code)] = code
        self.regs = [0]*8
        self.pc = entry
        self.flag = 0
        self.out = bytearray()
        self.mem[0xf000:0xf010] = key
        self.steps = 0

    def getb(self):
        if self.pc > 0xffff:
            self.pc = 0x10000
            return 0
        v = self.mem[self.pc]
        self.pc += 1
        return v

    def getimm(self):
        if self.pc + 4 > 0x10000:
            self.pc = 0x10000
            return 0
        v = struct.unpack_from('<I', self.mem, self.pc)[0]
        self.pc += 4
        return v

    def run(self, maxsteps=0x1312d00, trace=None, hooks=None):
        while True:
            if self.pc > 0xffff:
                return 0
            raw = self.mem[self.pc]; self.pc += 1
            op = DISP[raw]
            if op > 0x16:
                return M32
            self.steps += 1
            if self.steps > maxsteps:
                return (M32-1) & M32
            r = self.regs; m = self.mem
            if hooks and ('pre', self.pc-1) in hooks:
                hooks[('pre', self.pc-1)](self)
            if op == 0:
                pass
            elif op == 1:
                d = self.getb(); s = self.getb(); r[d & 7] = r[s & 7]
            elif op == 2:
                d = self.getb(); r[d & 7] = self.getimm()
            elif op == 3:
                d = self.getb(); s = self.getb(); imm = self.getimm()
                r[d & 7] = (r[s & 7] + imm) & M32
            elif op == 4:
                d = self.getb(); s = self.getb()
                a = r[s & 7] & 0xffff
                v = 0
                for i in range(4):
                    if a+i <= 0xffff:
                        v |= m[a+i] << (8*i)
                r[d & 7] = v
            elif op == 5:
                d = self.getb(); s = self.getb()
                a = r[d & 7] & 0xffff
                v = r[s & 7]
                for i in range(4):
                    if a+i <= 0xffff:
                        m[a+i] = (v >> (8*i)) & 0xff
            elif op == 6:
                d = self.getb(); s = self.getb()
                a = r[s & 7] & 0xffff
                r[d & 7] = m[a]
            elif op == 7:
                d = self.getb(); s = self.getb()
                a = r[d & 7] & 0xffff
                m[a] = r[s & 7] & 0xff
            elif op == 8:
                d = self.getb(); s = self.getb()
                r[d & 7] = (r[d & 7] + r[s & 7]) & M32
            elif op == 9:
                d = self.getb(); s = self.getb()
                r[d & 7] = (r[d & 7] - r[s & 7]) & M32
            elif op == 10:
                d = self.getb(); s = self.getb()
                r[d & 7] ^= r[s & 7]
            elif op == 11:  # shl r, rawbyte  (count = operand byte, masked 0x1f)
                d = self.getb(); s = self.getb()
                r[d & 7] = (r[d & 7] << (s & 0x1f)) & M32
            elif op == 12:  # shr r, rawbyte
                d = self.getb(); s = self.getb()
                r[d & 7] = r[d & 7] >> (s & 0x1f)
            elif op == 13:  # mul r, rawbyte  (multiplier = operand byte)
                d = self.getb(); s = self.getb()
                r[d & 7] = (r[d & 7] * (s & 0xff)) & M32
            elif op == 14:
                d = self.getb(); s = self.getb()
                r[d & 7] &= r[s & 7]
            elif op == 15:
                d = self.getb(); s = self.getb()
                self.flag = 1 if r[d & 7] == r[s & 7] else 0
            elif op == 16:  # je: jump if flag != 0
                imm = self.getimm()
                if self.flag != 0:
                    self.pc = imm
            elif op == 17:  # jne: jump if flag == 0
                imm = self.getimm()
                if self.flag == 0:
                    self.pc = imm
            elif op == 18:
                self.pc = self.getimm()
            elif op == 19:
                d = self.getb()
                if len(self.out) <= 0x1ff:
                    self.out.append(r[d & 7] & 0xff)
            elif op == 20:
                return 0
            elif op == 21:  # shlv: count = R[s]
                d = self.getb(); s = self.getb()
                r[d & 7] = (r[d & 7] << (r[s & 7] & 0x1f)) & M32
            elif op == 22:  # shrv
                d = self.getb(); s = self.getb()
                r[d & 7] = r[d & 7] >> (r[s & 7] & 0x1f)


def load(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\x7fVMB'
    rev = d[4]
    entry = struct.unpack_from('<H', d, 6)[0]
    code_len = struct.unpack_from('<I', d, 8)[0]
    bias = struct.unpack_from('<I', d, 0xc)[0]
    csum = struct.unpack_from('<I', d, 0x10)[0]
    code = d[0x20:0x20+code_len]
    return code, entry, bias, csum, d

if __name__ == '__main__':
    if len(sys.argv) > 1:
        path = sys.argv[1]
        keyhex = sys.argv[2] if len(sys.argv) > 2 else '00'*16
        code, entry, bias, csum, raw = load(path)
        vm = VM(code, bytes.fromhex(keyhex), entry)
        rc = vm.run()
        print('rc=%d steps=%d out=%r' % (rc, vm.steps, bytes(vm.out)))
        print('c000:', vm.mem[0xc000:0xc010].hex())
        print('b040:', vm.mem[0xb040:0xb050].hex())
        print('b000:', vm.mem[0xb000:0xb060].hex())
        print('b100:', vm.mem[0xb100:0xb110].hex())
        print('e000:', vm.mem[0xe000:0xe010].hex())
