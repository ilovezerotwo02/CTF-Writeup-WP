#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Last self-contained avenue: derive the DEK from the HPKE *public* material
itself (a broken implementation would do this), and try the relay data as the
HPKE recipient key in every simple arrangement."""
import base64, hashlib, hmac, itertools, json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey, X25519PublicKey)
from Crypto.Cipher import AES, ChaCha20_Poly1305

V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
j = json.loads(V.read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp = base64.b64decode(j["hpke"]["ciphertext_b64"])
ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
case_id = j["case_id"].encode()
schema = j["schema"].encode()
pol = bytes.fromhex(j["policy_digest_sha256"])

print(f"enc={enc.hex()}")
print(f"hp ={hp.hex()}")
print(f"ct ={ct.hex()}")
print(f"nonce={nonce.hex()}\n")

aads = [b"", case_id, schema, case_id + schema, schema + case_id, pol,
        j["case_id"].encode() + b":" + schema]

hits = []
def go(key, label, payload=None, is_dek=False):
    target = ct if payload is None else payload
    if len(key) not in (16, 24, 32):
        return
    for n in (nonce, nonce[:12], b"\0" * 12, enc[:12], hp[:12]):
        for aad in aads:
            try:
                c = AES.new(key, AES.MODE_GCM, nonce=n[:12])
                if aad:
                    c.update(aad)
                pt = c.decrypt_and_verify(target[:-16], target[-16:])
                hits.append((label, "AES", n.hex()[:8], aad, pt))
            except Exception:
                pass
    if len(key) == 32:
        for n in (nonce, nonce[:12], b"\0" * 12):
            for aad in aads:
                try:
                    c = ChaCha20_Poly1305.new(key=key, nonce=n[:12])
                    if aad:
                        c.update(aad)
                    pt = c.decrypt_and_verify(target[:-16], target[-16:])
                    hits.append((label, "CHACHA", n.hex()[:8], aad, pt))
                except Exception:
                    pass

# 1) DEK candidates from the public material
cands = {
    "enc": enc,
    "hp[:32]": hp[:32],
    "hp[-32:]": hp[-32:],
    "sha256(enc)": hashlib.sha256(enc).digest(),
    "sha256(hp[:32])": hashlib.sha256(hp[:32]).digest(),
    "sha256(enc+hp)": hashlib.sha256(enc + hp).digest(),
    "sha256(hp+enc)": hashlib.sha256(hp + enc).digest(),
    "sha256(enc+case)": hashlib.sha256(enc + case_id).digest(),
    "sha256(case+enc)": hashlib.sha256(case_id + enc).digest(),
    "sha256(enc+pol)": hashlib.sha256(enc + pol).digest(),
    "sha256(pol+enc)": hashlib.sha256(pol + enc).digest(),
    "sha256(nonce+pol)": hashlib.sha256(nonce + pol).digest(),
}
for n, k in cands.items():
    go(k, n)

# 2) use the encoded 3-byte flow ids as a hint: maybe the DEK is hp_ct XOR something
#    try hp's first 32 bytes XOR ct?

# 3) X25519 with enc as *private* key (broken impl: sk == enc)
try:
    sk = X25519PrivateKey.from_private_bytes(enc)
    pkR = sk.public_key().public_bytes_raw()
    # DH with itself
    dh = sk.exchange(X25519PublicKey.from_public_bytes(enc))
    for nm, k in {"DH(enc,enc)": dh, "sha256 DH": hashlib.sha256(dh).digest(),
                  "pkR": pkR}.items():
        go(k, nm)
except Exception as e:
    print("enc as sk failed:", e)

if hits:
    for h in hits:
        print(f"*** HIT {h[0]} [{h[1]}] nonce={h[2]} aad={h[3]!r} -> {h[4]!r}")
else:
    print("[-] all negative: the DEK is NOT derivable from public material alone")
    print("    => HPKE recipient private key REALLY must come from outside")
