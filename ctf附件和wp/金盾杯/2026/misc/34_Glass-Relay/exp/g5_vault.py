#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Decode the vault JSON precisely and characterise its crypto parameters."""
import base64, json, hashlib
from pathlib import Path

V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
raw = V.read_text(encoding="utf-8")
print("[*] raw JSON:")
print(raw)
print()

j = json.loads(raw)
ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp_ct = base64.b64decode(j["hpke"]["ciphertext_b64"])

print(f"case_id            = {j['case_id']}")
print(f"schema             = {j['schema']}")
print(f"policy_digest      = {j['policy_digest_sha256']}")
print()
print(f"ciphertext_b64     : {len(ct)} bytes")
print(f"nonce_b64          : {len(nonce)} bytes -> {nonce.hex()}")
print(f"hpke.enc_b64       : {len(enc)} bytes")
print(f"hpke.ciphertext_b64: {len(hp_ct)} bytes")
print()
print(f"  -> enc {len(enc)}B + hp_ct {len(hp_ct)}B  (cp32 + ? )")
print(f"  -> 32-byte enc implies X25519 (P-256 would be 65B)")

# key observations
print("\n[*] inference:")
print("  enc = 32 bytes -> X25519 ephemeral public key")
print("  hpke.ciphertext_b64 contains the wrapped/hpke-encrypted DEK")
print("  nonce = 12 bytes -> AES-256-GCM nonce for the main ciphertext")
print("  policy_digest_sha256 = 64 hex chars -> integrity anchor")

# is the main ciphertext = plaintext_len + 16 (GCM tag)?
print(f"\n[*] main ct {len(ct)} bytes => plaintext {len(ct)-16} bytes if AES-GCM")
print(f"[*] hpke ct {len(hp_ct)} bytes => plaintext {len(hp_ct)-16} bytes if AES-GCM")

# check policy digest against candidate strings
print("\n[*] does policy_digest match sha256 of anything obvious?")
target = j["policy_digest_sha256"]
cands = [
    j["case_id"], j["schema"], j["case_id"] + j["schema"],
    j["schema"] + j["case_id"],
    "glass-relay-threshold-vault-v6",
    j["case_id"] + ":" + j["schema"],
    j["case_id"] + "/" + j["schema"],
]
for c in cands:
    h = hashlib.sha256(c.encode()).hexdigest()
    if h == target:
        print(f"    MATCH: sha256({c!r})")
print("    (no match)" if all(hashlib.sha256(c.encode()).hexdigest() != target for c in cands) else "")
