#!/usr/bin/env python3
"""Try XOR combinations of known values as tickets."""
import subprocess, hashlib
from pathlib import Path

ROOT = Path('/mnt/d/桌面/jdxab/reverse/2_EREBOS/attachments/__triage_extract__/src/erebos')
TARGET = (ROOT / 'target.bin').read_bytes()
VAULT = (ROOT / 'vault.bin').read_bytes()
VAULT_MAC = VAULT[85:117]
VAULT_CT = VAULT[24:85]
VAULT_NONCE = VAULT[8:20]

def oracle(ticket: bytes) -> bytes:
    r = subprocess.run(['./loom_oracle', ticket.hex()], cwd=str(ROOT),
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
    return r.stdout[:32]

print(f'TARGET   = {TARGET.hex()}', flush=True)
print(f'VAULT_MAC= {VAULT_MAC.hex()}', flush=True)

candidates = {
    'target XOR vault_mac': bytes(a^b for a,b in zip(TARGET, VAULT_MAC)),
    'vault_mac itself': VAULT_MAC,
    'sha256(target XOR vault_mac)': hashlib.sha256(bytes(a^b for a,b in zip(TARGET, VAULT_MAC))).digest(),
    'vault_ct first32': VAULT_CT[:32],
    'vault_ct last32': VAULT_CT[29:61],
    'nonce+zeros': VAULT_NONCE + bytes(20),
    'sha256(vault_ct)': hashlib.sha256(VAULT_CT).digest(),
    'sha256(vault_mac)': hashlib.sha256(VAULT_MAC).digest(),
    'sha256(vault_header)': hashlib.sha256(VAULT[:24]).digest(),
    'sha256(target+vault_mac)': hashlib.sha256(TARGET + VAULT_MAC).digest(),
    'sha256(vault_mac+target)': hashlib.sha256(VAULT_MAC + TARGET).digest(),
    'md5(target)+md5(vault_mac)': hashlib.md5(TARGET).digest() + hashlib.md5(VAULT_MAC).digest(),
}

for name, c in candidates.items():
    out = oracle(c)
    m = out == TARGET
    print(f'  {name}: match={m}', flush=True)
    if m:
        print(f'\n*** FOUND TICKET: {c.hex()} ***', flush=True)
        break

print('\nDone.', flush=True)
