#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISCTF 2026 - pwn / ez_pwn   key recovery + exploit

vmd is a stripped, non-PIE ELF64 bytecode-VM interpreter.  session.vmb is a
recorded session: a 0x20-byte header plus 0x960 bytes of bytecode.  The first
block of the bytecode is a self-decrypting stub; the decrypted tail loads the
16-byte candidate key from VM memory at 0xf000, pushes it through a
substitution / permutation / xor / rotate / dword-mix / chained-add pipeline and
compares the 16-byte result against a constant table at 0xb040.

The ACCEPT/REJECT decision lives entirely inside the bytecode - the host binary
performs no extra check - so recovering the key is sufficient.

This script:
  1. parses and verifies the record,
  2. re-implements the VM faithfully and runs the bytecode once with an all-zero
     key to harvest the constant tables the program builds for itself,
  3. self-tests the analytic forward model against the emulator,
  4. inverts every stage analytically to recover the key,
  5. re-runs the bytecode to confirm ACCEPT,
  6. optionally submits to a remote service and/or re-checks with the real vmd.

Usage:
    python3 exp.py                        # recover key from ./session.vmb
    python3 exp.py session.vmb            # explicit record path
    python3 exp.py session.vmb --check    # + verify with the real ./vmd binary
    python3 exp.py session.vmb HOST PORT  # + submit to a remote vmd
"""

import os
import random
import socket
import struct
import subprocess
import sys

M32 = 0xFFFFFFFF

# ---------------------------------------------------------------------------
# raw-opcode -> opcode dispatch table.
# vmd builds it at runtime as  disp[op] = sbox[ ((bias>>8)^(bias>>16)^bias^(bias>>24)) ^ op ]
# where bias is the header's csum_bias field and sbox is 256 bytes of .rodata at
# 0x4020a0.  For this record bias = 0x6d2e41a7, the derived byte is 0xa5.  The
# table below was dumped live from vmd's ctx+0x10020; it is a permutation of 0..255.
# ---------------------------------------------------------------------------
DISP = bytes([
    189, 227, 179, 221, 124, 81, 34, 203, 140, 109, 70, 55, 126, 87, 195, 84,
    78, 147, 110, 133, 193, 62, 215, 59, 22, 216, 255, 32, 12, 135, 207, 146,
    181, 103, 149, 107, 159, 113, 183, 226, 233, 176, 201, 28, 241, 92, 30, 23,
    54, 106, 218, 123, 20, 246, 200, 254, 231, 25, 165, 235, 223, 31, 240, 121,
    245, 16, 237, 214, 166, 19, 247, 17, 222, 239, 230, 192, 82, 1, 26, 97,
    138, 161, 142, 79, 42, 66, 2, 13, 160, 122, 118, 180, 50, 137, 210, 191,
    108, 53, 206, 143, 130, 77, 14, 60, 98, 243, 6, 211, 86, 158, 90, 213,
    162, 37, 134, 112, 184, 102, 182, 4, 229, 187, 236, 114, 88, 128, 94, 164,
    169, 172, 69, 234, 45, 125, 96, 212, 217, 196, 252, 3, 155, 9, 205, 29,
    117, 27, 95, 35, 8, 156, 10, 194, 73, 43, 132, 44, 167, 52, 148, 24,
    244, 238, 18, 65, 5, 80, 71, 120, 33, 11, 104, 75, 0, 99, 68, 150,
    61, 157, 153, 72, 228, 83, 51, 56, 151, 21, 174, 63, 251, 232, 178, 101,
    198, 253, 209, 91, 185, 39, 105, 93, 100, 177, 119, 67, 188, 152, 46, 186,
    48, 7, 220, 141, 199, 76, 131, 116, 219, 208, 250, 47, 173, 242, 127, 38,
    144, 224, 175, 197, 64, 57, 154, 49, 190, 202, 168, 115, 85, 225, 171, 41,
    163, 40, 111, 15, 89, 136, 249, 170, 204, 145, 129, 58, 74, 36, 248, 139,
])


# ---------------------------------------------------------------------------
# vmd VM re-implementation (semantics taken from vmd .text 0x4013b2..0x401860)
# ---------------------------------------------------------------------------
class VM(object):
    """Faithful re-implementation of vmd's interpreter.

    Quirks that matter and are reproduced here:
      * op11 shl / op12 shr / op13 mul take their second operand as a LITERAL
        byte, not a register index (op21/op22 are the register variants).
      * ld32/st32 zero-fill / drop bytes whose address would exceed 0xffff
        instead of aborting.
      * the pc is a 16-bit address space; running past 0xffff is a clean halt.
      * je jumps when the compare flag is SET, jne when it is CLEAR.
      * putc silently drops output once the 0x200-byte buffer is full.
    """

    MAXSTEP = 0x1312D00

    def __init__(self, code, key, entry=0):
        self.mem = bytearray(0x10000)
        self.mem[0:len(code)] = code
        self.regs = [0] * 8
        self.pc = entry
        self.flag = 0
        self.out = bytearray()
        self.mem[0xF000:0xF010] = key
        self.steps = 0

    def _getb(self):
        if self.pc > 0xFFFF:
            self.pc = 0x10000
            return 0
        v = self.mem[self.pc]
        self.pc += 1
        return v

    def _getimm(self):
        if self.pc + 4 > 0x10000:
            self.pc = 0x10000
            return 0
        v = struct.unpack_from('<I', self.mem, self.pc)[0]
        self.pc += 4
        return v

    def run(self, hooks=None):
        while True:
            if self.pc > 0xFFFF:
                return 0                              # ran off the address space
            raw = self.mem[self.pc]
            self.pc += 1
            op = DISP[raw]
            if op > 0x16:
                return M32                            # invalid opcode -> vm fault
            self.steps += 1
            if self.steps > self.MAXSTEP:
                return (M32 - 1) & M32                # step budget exhausted
            r, m = self.regs, self.mem
            if hooks is not None:
                h = hooks.get(self.pc - 1)
                if h is not None:
                    h(self)
            if op == 0:                               # nop
                pass
            elif op == 1:                             # mov r, r
                d = self._getb(); s = self._getb(); r[d & 7] = r[s & 7]
            elif op == 2:                             # ldi r, imm32
                d = self._getb(); r[d & 7] = self._getimm()
            elif op == 3:                             # addi r, r, imm32
                d = self._getb(); s = self._getb()
                r[d & 7] = (r[s & 7] + self._getimm()) & M32
            elif op == 4:                             # ld32 r, [r]
                d = self._getb(); s = self._getb()
                a = r[s & 7] & 0xFFFF
                v = 0
                for i in range(4):
                    if a + i <= 0xFFFF:
                        v |= m[a + i] << (8 * i)
                r[d & 7] = v
            elif op == 5:                             # st32 [r], r
                d = self._getb(); s = self._getb()
                a = r[d & 7] & 0xFFFF
                v = r[s & 7]
                for i in range(4):
                    if a + i <= 0xFFFF:
                        m[a + i] = (v >> (8 * i)) & 0xFF
            elif op == 6:                             # ldb r, [r]
                d = self._getb(); s = self._getb()
                r[d & 7] = m[r[s & 7] & 0xFFFF]
            elif op == 7:                             # stb [r], r
                d = self._getb(); s = self._getb()
                m[r[d & 7] & 0xFFFF] = r[s & 7] & 0xFF
            elif op == 8:                             # add
                d = self._getb(); s = self._getb()
                r[d & 7] = (r[d & 7] + r[s & 7]) & M32
            elif op == 9:                             # sub
                d = self._getb(); s = self._getb()
                r[d & 7] = (r[d & 7] - r[s & 7]) & M32
            elif op == 10:                            # xor
                d = self._getb(); s = self._getb()
                r[d & 7] ^= r[s & 7]
            elif op == 11:                            # shl r, LITERAL
                d = self._getb(); b = self._getb()
                r[d & 7] = (r[d & 7] << (b & 0x1F)) & M32
            elif op == 12:                            # shr r, LITERAL
                d = self._getb(); b = self._getb()
                r[d & 7] = r[d & 7] >> (b & 0x1F)
            elif op == 13:                            # mul r, LITERAL
                d = self._getb(); b = self._getb()
                r[d & 7] = (r[d & 7] * (b & 0xFF)) & M32
            elif op == 14:                            # and
                d = self._getb(); s = self._getb()
                r[d & 7] &= r[s & 7]
            elif op == 15:                            # cmpeq -> flag
                d = self._getb(); s = self._getb()
                self.flag = 1 if r[d & 7] == r[s & 7] else 0
            elif op == 16:                            # je imm32 (flag set)
                imm = self._getimm()
                if self.flag != 0:
                    self.pc = imm
            elif op == 17:                            # jne imm32 (flag clear)
                imm = self._getimm()
                if self.flag == 0:
                    self.pc = imm
            elif op == 18:                            # jmp imm32
                self.pc = self._getimm()
            elif op == 19:                            # putc
                d = self._getb()
                if len(self.out) <= 0x1FF:
                    self.out.append(r[d & 7] & 0xFF)
            elif op == 20:                            # halt
                return 0
            elif op == 21:                            # shl r, r
                d = self._getb(); s = self._getb()
                r[d & 7] = (r[d & 7] << (r[s & 7] & 0x1F)) & M32
            elif op == 22:                            # shr r, r
                d = self._getb(); s = self._getb()
                r[d & 7] = r[d & 7] >> (r[s & 7] & 0x1F)


# ---------------------------------------------------------------------------
# record parsing
# ---------------------------------------------------------------------------
def load_record(path):
    d = open(path, 'rb').read()
    if len(d) < 0x20:
        raise SystemExit('[-] %s: record too short' % path)
    if d[:4] != b'\x7fVMB':
        raise SystemExit('[-] %s: not a record' % path)
    if d[4] != 3:
        raise SystemExit('[-] %s: unsupported revision %d' % (path, d[4]))
    entry = struct.unpack_from('<H', d, 0x06)[0]
    code_len = struct.unpack_from('<I', d, 0x08)[0]
    bias = struct.unpack_from('<I', d, 0x0C)[0]
    csum = struct.unpack_from('<I', d, 0x10)[0]
    if code_len + 0x20 > len(d):
        raise SystemExit('[-] %s: truncated body' % path)
    code = d[0x20:0x20 + code_len]
    real = (sum(code) * 31 + bias) & M32
    if real != csum:
        raise SystemExit('[-] checksum mismatch: %08x != %08x' % (real, csum))
    return code, entry, bias, csum, d


def audit_tag(raw, code_len):
    """vmd --audit decodes 16 bytes stored right after the bytecode.

    plain[i] = tag[i] ^ T[i] ^ (0x1d*i),  T = .rodata 0x402080.
    Purely a self-check label; it is NOT the key.
    """
    off = 0x20 + code_len
    # vmd's own guard is `code_len + 0x30 <= filesize` (0x401da8), not off + 0x30
    if code_len + 0x30 > len(raw):
        return None
    T = bytes.fromhex('3f9a51c70de274b61c8a47d366f0259b')
    tag = raw[off:off + 16]
    return bytes(tag[i] ^ T[i] ^ ((0x1D * i) & 0xFF) for i in range(16))


# ---------------------------------------------------------------------------
# key-check pipeline
# ---------------------------------------------------------------------------
class Cipher(object):
    """The bytecode's key check, once the tables it builds for itself are known."""

    def __init__(self, e000, b000, b100):
        self.E = e000                                   # 256-byte substitution
        self.B = b000                                   # 0x56 bytes of constants
        self.P = b100                                   # 16-byte permutation
        self.invE = [0] * 256
        for i, v in enumerate(self.E):
            self.invE[v] = i
        self.invP = [0] * 16
        for i, v in enumerate(self.P):
            self.invP[v] = i
        self.target = self.B[0x40:0x50]
        self.sh = (self.B[0x54] >> 3) & 0xF
        self.n = self.B[0x54] & 7
        self.inv33 = pow(33, -1, 1 << 32)

    # ---- forward ---------------------------------------------------------
    def _S(self, c):
        return [self.E[x] for x in c]

    def _P(self, c):
        return [c[self.P[i]] for i in range(16)]

    def _X(self, c, off):
        return [c[i] ^ self.B[off + i] for i in range(16)]

    def forward(self, key):
        c = list(key)
        c = self._S(c); c = self._P(c); c = self._X(c, 0x00)
        c = self._S(c); c = self._P(c); c = self._X(c, 0x10)
        c = self._S(c); c = self._P(c); c = self._X(c, 0x20); c = self._X(c, 0x30)
        c = self._P(c); c = self._S(c)
        # rotate: t[(i+sh)&0xf] = c[i];  out[i] = (t[i]<<n | t[i+1]>>(8-n)) & 0xff
        t = [0] * 16
        for i in range(16):
            t[(i + self.sh) & 0xF] = c[i]
        nn = self.n
        c = [((((t[i] << nn) & 0xFF) + (t[(i + 1) & 0xF] >> (8 - nn))) & 0xFF)
             for i in range(16)]
        # per-dword mix: w -> ROL32(w*33 + k, 11)
        for d in range(4):
            w = int.from_bytes(bytes(c[4 * d:4 * d + 4]), 'little')
            y = (w * 33 + self.B[0x50 + d]) & M32
            w = ((y << 11) | (y >> 21)) & M32
            c[4 * d:4 * d + 4] = list(w.to_bytes(4, 'little'))
        # chained add: acc = (acc + c[i] + i*7) & 0xff, seeded with B[0x55]
        acc = self.B[0x55]
        out = [0] * 16
        for i in range(16):
            acc = (acc + c[i] + i * 7) & 0xFF
            out[i] = acc
        return bytes(out)

    # ---- inverse ---------------------------------------------------------
    def solve(self):
        tgt = list(self.target)

        # undo chained add:  out[i] = out[i-1] + c[i] + i*7
        pre = [0] * 16
        prev = [self.B[0x55]] + tgt          # prev[i] = out[i-1]
        for i in range(16):
            pre[i] = (prev[i + 1] - prev[i] - i * 7) & 0xFF

        # undo per-dword mix:  y = ror32(z,11);  w = (y - k) * 33^-1 mod 2^32
        for d in range(4):
            z = int.from_bytes(bytes(pre[4 * d:4 * d + 4]), 'little')
            y = ((z >> 11) | (z << 21)) & M32
            w = ((y - self.B[0x50 + d]) * self.inv33) & M32
            pre[4 * d:4 * d + 4] = list(w.to_bytes(4, 'little'))

        # undo rotate.  out[i] = (t[i]<<n) + (t[i+1]>>(8-n)); the high nibble of
        # out[i] is the low nibble of t[i], the low nibble is the high nibble of
        # t[i+1], so one linear pass over the pair recovers t exactly.
        t = [0] * 16
        for i in range(16):
            t[i] = ((pre[(i - 1) & 0xF] & 0x0F) << 4) | (pre[i] >> 4)
        s = [t[(i + self.sh) & 0xF] for i in range(16)]

        # undo the S/P/X ladder in reverse
        s = [self.invE[x] for x in s]                     # S
        s = [s[self.invP[i]] for i in range(16)]          # P
        s = [s[i] ^ self.B[0x30 + i] for i in range(16)]  # X3
        s = [s[i] ^ self.B[0x20 + i] for i in range(16)]  # X2
        s = [s[self.invP[i]] for i in range(16)]          # P
        s = [self.invE[x] for x in s]                     # S
        s = [s[i] ^ self.B[0x10 + i] for i in range(16)]  # X1
        s = [s[self.invP[i]] for i in range(16)]          # P
        s = [self.invE[x] for x in s]                     # S
        s = [s[i] ^ self.B[0x00 + i] for i in range(16)]  # X0
        s = [s[self.invP[i]] for i in range(16)]          # P
        s = [self.invE[x] for x in s]                     # S
        return bytes(s)


CHECKPOINT = 0x0882      # final compare; c000[0:16] is the pipeline output


def harvest_tables(code, entry):
    """Run the bytecode once with a zero key and snapshot the self-built tables."""
    snap = {}

    def hook(v):
        snap['E'] = bytes(v.mem[0xE000:0xE100])
        snap['B'] = bytes(v.mem[0xB000:0xB056])
        snap['P'] = bytes(v.mem[0xB100:0xB110])

    vm = VM(code, bytes(16), entry)
    vm.run(hooks={CHECKPOINT: hook})
    for k in ('E', 'B', 'P'):
        if k not in snap:
            raise SystemExit('[-] failed to harvest table %s' % k)
    return Cipher(snap['E'], snap['B'], snap['P'])


def emulate_output(code, entry, key):
    """Run the bytecode and return (pipeline output, verdict)."""
    box = {}

    def hook(v):
        box['c000'] = bytes(v.mem[0xC000:0xC010])

    vm = VM(code, key, entry)
    vm.run(hooks={CHECKPOINT: hook})
    return box.get('c000', b''), bytes(vm.out)


def find_file(name, prefer_dir=None):
    """Locate a challenge file: explicit path, cwd, ./x/, or next to this script."""
    cands = []
    if os.path.isabs(name) or os.path.exists(name):
        return name
    here = os.path.dirname(os.path.abspath(__file__))
    for d in ('.', './x', here, os.path.join(here, 'x')):
        cands.append(os.path.join(d, name))
    if prefer_dir:
        cands.insert(0, os.path.join(prefer_dir, name))
    for c in cands:
        if os.path.exists(c):
            return c
    return name


def main():
    args = sys.argv[1:]
    path = None
    host = port = None
    do_check = False

    # flags first, so `exp.py --check` doesn't treat the flag as a path
    if '--check' in args:
        args.remove('--check')
        do_check = True
    if args and not args[0].isdigit() and not args[0].startswith('-'):
        path = args.pop(0)
    if len(args) >= 2:
        host, port = args[0], int(args[1])

    path = find_file('session.vmb') if path is None else find_file(path)

    code, entry, bias, csum, raw = load_record(path)
    print('[*] record      : %s  (%d bytes)' % (path, len(raw)))
    print('[*] code_len    : 0x%x   entry: 0x%x   csum_bias: 0x%08x'
          % (len(code), entry, bias))
    print('[*] checksum    : 0x%08x  OK' % csum)

    decoy = audit_tag(raw, len(code))
    if decoy is not None:
        print('[*] audit tag   : %s   (vmd --audit output, NOT the key)'
              % decoy.hex())

    cipher = harvest_tables(code, entry)
    print('[*] tables      : E000(256B) B000(0x56B) B100(16B) harvested')
    print('[*] target      : %s' % cipher.target.hex())
    print('[*] rotate      : sh=%d n=%d' % (cipher.sh, cipher.n))

    # self-test: the analytic forward model must reproduce the emulator exactly
    rnd = random.Random(0xE2)
    for _ in range(4):
        k = bytes(rnd.randrange(256) for _ in range(16))
        emu, _ = emulate_output(code, entry, k)
        if emu != cipher.forward(k):
            raise SystemExit('[-] forward model does not match the emulator')
    print('[*] self-test   : forward model == emulator on 4 random keys')

    key = cipher.solve()
    print('[+] recovered key (32 hex) = %s' % key.hex())
    print('[+] forward(key)           = %s' % cipher.forward(key).hex())

    _, verdict = emulate_output(code, entry, key)
    print('[+] VM verdict             = %r' % verdict)
    if verdict != b'ACCEPT\n':
        raise SystemExit('[-] recovered key is not accepted')
    print('[+] local check            = ACCEPT')

    if do_check:
        vmd = find_file('vmd')
        if os.path.exists(vmd):
            r = subprocess.run([os.path.abspath(vmd), key.hex(), path],
                               capture_output=True, text=True)
            print('[*] %s %s %s' % (vmd, key.hex(), path))
            print('    rc=%d stdout=%r stderr=%r'
                  % (r.returncode, r.stdout.strip(), r.stderr.strip()))
        else:
            print('[!] ./vmd not present, skipping binary cross-check')

    if host:
        print('[*] submitting to %s:%d' % (host, port))
        s = socket.create_connection((host, port), timeout=10)
        s.settimeout(3)
        try:
            sys.stdout.write(s.recv(4096).decode('utf-8', 'replace'))
        except socket.timeout:
            pass
        s.sendall(key.hex().encode() + b'\n')
        s.settimeout(10)
        chunks = []
        try:
            while True:
                b = s.recv(4096)
                if not b:
                    break
                chunks.append(b)
        except socket.timeout:
            pass
        resp = b''.join(chunks).decode('utf-8', 'replace')
        sys.stdout.write(resp)
        if 'ISCTF{' in resp:
            i = resp.index('ISCTF{')
            print('\n[+] FLAG: %s' % resp[i:resp.index('}', i) + 1])
        s.close()


if __name__ == '__main__':
    main()
