#!/usr/bin/env python3
"""EREBOS solver: find the 32-byte ticket such that SPN(ticket)[:32] == target.bin."""
import subprocess, hashlib, itertools, os, sys
from pathlib import Path

ROOT = Path('/mnt/d/桌面/jdxab/reverse/2_EREBOS/attachments/__triage_extract__/src/erebos')
TARGET = (ROOT / 'target.bin').read_bytes()
assert len(TARGET) == 32

# Build oracle (patched loom that outputs SPN result instead of comparing)
def make_oracle():
    b = bytearray((ROOT / 'loom').read_bytes())
    # NOP the first compare (always pass)
    b[0x14cb:0x14d1] = b'\x90' * 6
    # Patch second compare area: lea rdi,[rsp+0x60]; jmp to code cave at 0x404800
    # We'll overwrite the area at 0x4014ed with a jump to our code cave
    import struct
    cave = 0x404800
    off = 0x4800
    code = b''
    code += bytes.fromhex('488dbc2460000000')       # lea rsi, [rsp+0x60]
    code += bytes.fromhex('ba20000000')              # mov edx, 32
    code += bytes.fromhex('bf01000000')              # mov edi, 1
    code += bytes.fromhex('b801000000')              # mov eax, 1 (write)
    code += bytes.fromhex('0f05')                    # syscall
    code += bytes.fromhex('bf3c000000')              # mov edi, 60
    code += bytes.fromhex('31f6')                    # xor esi, esi
    code += bytes.fromhex('b83c000000')              # mov eax, 60 (exit)
    code += bytes.fromhex('0f05')                    # syscall
    b[off:off+len(code)] = code
    src = 0x14ed
    b[src:src+5] = b'\xe9' + struct.pack('<i', cave - (0x4014ed + 5))
    p = ROOT / 'loom_oracle'
    p.write_bytes(b)
    p.chmod(0o755)
    return p

oracle_path = make_oracle()
print(f'Oracle built: {oracle_path}', flush=True)

def oracle(ticket: bytes) -> bytes:
    r = subprocess.run(['./loom_oracle', ticket.hex()], cwd=str(ROOT),
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
    return r.stdout[:32]

# Quick sanity check
z = oracle(bytes(32))
print(f'oracle(0) = {z.hex()}', flush=True)
print(f'target    = {TARGET.hex()}', flush=True)
print(f'match     = {z == TARGET}', flush=True)

# Try simple candidates
candidates = [
    TARGET,
    hashlib.sha256(TARGET).digest(),
    hashlib.sha256(b'EREBOS').digest(),
    hashlib.sha256(b'loom').digest(),
    hashlib.sha256(b'sealed loom').digest(),
    hashlib.sha256(b'thirty-two threads').digest(),
    hashlib.sha256(b'LOOMBOX1').digest(),
    hashlib.sha256(b'flag').digest(),
    hashlib.md5(b'EREBOS').digest() + hashlib.md5(b'loom').digest(),
    bytes(range(32)),
    bytes(31) + b'\x01',
    bytes(31) + b'\xff',
    b'\x01' * 32,
    b'\xff' * 32,
]

print('\nTrying simple candidates...', flush=True)
for i, c in enumerate(candidates):
    out = oracle(c)
    m = out == TARGET
    print(f'  [{i}] {c.hex()[:32]}... -> match={m}', flush=True)
    if m:
        print(f'FOUND TICKET: {c.hex()}', flush=True)
        break

# Try XOR of all loom ledger strings
import re
loom_data = (ROOT / 'loom').read_bytes()
ledger_vals = [bytes.fromhex(m.group(1).decode()) for m in re.finditer(rb'loom ledger / spool ([0-9a-f]{64})', loom_data)]
print(f'\nFound {len(ledger_vals)} ledger values', flush=True)
if ledger_vals:
    xor_all = bytes(32)
    for v in ledger_vals:
        xor_all = bytes(a ^ b for a, b in zip(xor_all, v))
    out = oracle(xor_all)
    print(f'XOR all ledgers -> match={out == TARGET}', flush=True)
    if out == TARGET:
        print(f'FOUND TICKET: {xor_all.hex()}', flush=True)

print('\nDone.', flush=True)
