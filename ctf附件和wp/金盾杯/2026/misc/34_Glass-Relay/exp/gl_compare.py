#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare the vault's HPKE enc with the relay blocks, and check key validity."""
import base64, json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PublicKey

j = json.loads(Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
               .read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp = base64.b64decode(j["hpke"]["ciphertext_b64"])
main_ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])

print("vault enc  =", enc.hex())
try:
    X25519PublicKey.from_public_bytes(enc)
    print("  -> valid X25519 public key")
except Exception as e:
    print("  -> INVALID X25519 pubkey:", e)

print("\nvault hp_ct =", hp.hex())
print("vault ct    =", main_ct.hex())
print("vault nonce =", nonce.hex())

blocks = {
    4433: "960062aa57c89aeed3b5f9692a476586f752139372a65beeaf7853aeedb51c53",
    4434: "96010894d3b41865ff855c2ef38c021a642124643537485ffbbaa4b9e567d086",
    4435: "9602cd07605fa9e679483f827c71112d3c0c138e9e67f09673e63c901cd15620",
    4436: "9603a513db8633576efa5345396d26d0449dd5e011b01a11041ac17fcd91a55c",
}
print("\nrelay first blocks (32B) and their 23-byte tails:")
for p, h in blocks.items():
    b = bytes.fromhex(h)
    print(f"  {p}: full={b.hex()}")
    print(f"        tail23={b[9:].hex()}  as X25519 sk valid: ", end="")
    try:
        from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
        X25519PrivateKey.from_private_bytes(b[9:] + b"\0" * 9)
        print("yes(32B padded)")
    except Exception as e:
        print("no", e)

# Does any 32-byte block equal enc?
print("\n[*] equality checks:")
for p, h in blocks.items():
    b = bytes.fromhex(h)
    print(f"  {p}: block==enc {b==enc}  block[9:]+pad==enc {b[9:]+bytes(9)==enc}  "
          f"block in hp_ct {b in hp}  block in main_ct {b in main_ct}")

# Concatenate all 4 tails (92 bytes) and look for a 32-byte prefix == enc
tails = b"".join(bytes.fromhex(blocks[p])[9:] for p in (4433, 4434, 4435, 4436))
print(f"\n[*] all tails {len(tails)} bytes")
print(f"    tails[:32] == enc ? {tails[:32]==enc}")
for i in range(0, len(tails)-32+1):
    if tails[i:i+32] == enc:
        print(f"    enc found at tails[{i}]")
