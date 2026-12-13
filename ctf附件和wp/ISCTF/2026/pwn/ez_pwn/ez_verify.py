#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify my published table-generation formulas against the emulator's tables."""
import sys
sys.path.insert(0, '/mnt/d/桌面/笔记/src/_wsl')
from ez_vm import VM, load

CODE, ENTRY, BIAS, CSUM, RAW = load('/home/zerotwo/isctf4/ezpwn/x/session.vmb')
snap = {}
VM(CODE, bytes(16), ENTRY).run(hooks={('pre', 0x062b): lambda v: snap.update(
    E=bytes(v.mem[0xE000:0xE100]),
    B=bytes(v.mem[0xB000:0xB056]),
    P=bytes(v.mem[0xB100:0xB110]))})
E, B, P = snap['E'], snap['B'], snap['P']

# --- E000: LCG x = (x*0x71 + 0x2b) & 0xff ; idx = x ^ (i>>2) ; Fisher-Yates i=255..1
t = list(range(256))
x = 0x5b
for i in range(0xff, 0, -1):
    x = (x * 0x71 + 0x2b) & 0xff
    idx = (x ^ (i >> 2)) & 0xff
    t[i], t[idx] = t[idx], t[i]
print('E000 from formula :', bytes(t) == E, ' (match)' if bytes(t) == E else '')

# --- B100: LCG x = (x*0x61 + 0x1d) & 0xf ; idx = (x ^ (i>>1)) & 0xf ; i=15..1
u = list(range(16))
x = 0x37
for i in range(0xf, 0, -1):
    x = (x * 0x61 + 0x1d) & 0xf
    idx = (x ^ (i >> 1)) & 0xf
    u[i], u[idx] = u[idx], u[i]
print('B100 from formula :', bytes(u) == P, ' (match)' if bytes(u) == P else '')
print('  formula ->', bytes(u).hex())
print('  emulator->', P.hex())

# --- B000
w = bytearray()
prev = 0x2b
for i in range(0x56):
    prev = (prev * 137 + 0x49 + (i >> 4) * 19 + (i & 0xf) * 31) & 0xff
    w.append(prev ^ E[(i * 13 + 7) & 0xff])
print('B000 from formula :', bytes(w) == B, ' (match)' if bytes(w) == B else '')
if bytes(w) != B:
    print('  formula ->', bytes(w).hex())
    print('  emulator->', B.hex())

# --- self-decrypt key stream check on one byte
i = 5
ks = E[(i * 7 + 3) & 0xff] ^ ((i * 53 + 0xb) & 0xff)
print('self-decrypt keystream[i=5] = 0x%02x' % ks)
