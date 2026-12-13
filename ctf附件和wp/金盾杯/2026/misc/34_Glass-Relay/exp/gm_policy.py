#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""policy_digest = e1e75d82d66d2dfebe99ac44333c80dfee7c5cd7493eb3eb88b59d91ff00a12b
Test it as (a) the DEK, (b) an X25519 private key for HPKE, (c) HKDF salt for a
key derivation from the relay session ids."""
import base64, hashlib, hmac, json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from Crypto.Cipher import AES

j = json.loads(Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
               .read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp = base64.b64decode(j["hpke"]["ciphertext_b64"])
ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
pol = bytes.fromhex(j["policy_digest_sha256"])
case_id = j["case_id"].encode()
schema = j["schema"].encode()

print(f"policy_digest as bytes: {pol.hex()}")
print(f"len {len(pol)}")

# ---- (a) as AES-GCM key for the main ct
for aad in (b"", case_id, schema, case_id + schema):
    try:
        c = AES.new(pol, AES.MODE_GCM, nonce=nonce[:12])
        if aad:
            c.update(aad)
        print("*** HIT as DEK:", c.decrypt_and_verify(ct[:-16], ct[-16:]), aad)
    except Exception:
        pass
print("(a) as DEK: no")

# ---- (b) as X25519 private key -> raw DH with enc, then try as key directly
try:
    sk = X25519PrivateKey.from_private_bytes(pol)
    pk = X25519PublicKey.from_public_bytes(enc)
    dh = sk.exchange(pk)
    print(f"(b) DH(policy_digest, enc) = {dh.hex()}")
    for key in (dh, hashlib.sha256(dh).digest(),
                hmac.new(dh, case_id, hashlib.sha256).digest()):
        for aad in (b"", case_id, schema):
            try:
                c = AES.new(key, AES.MODE_GCM, nonce=nonce[:12])
                if aad:
                    c.update(aad)
                print("*** HIT via raw DH:", c.decrypt_and_verify(ct[:-16], ct[-16:]))
            except Exception:
                pass
    print("(b) raw DH: no")
except Exception as e:
    print("(b) failed:", e)

# ---- (c) HKDF from session ids with policy_digest as salt
SID = {
    4433: bytes.fromhex("57c89aeed3b5f969"),
    4434: bytes.fromhex("d3b41865ff855c2e"),
    4435: bytes.fromhex("605fa9e679483f82"),
    4436: bytes.fromhex("db8633576efa5345"),
}
def hkdf(ikm, salt, info, L=32):
    prk = hmac.new(salt or b"\0" * 32, ikm, hashlib.sha256).digest()
    out, t, i = b"", b"", 1
    while len(out) < L:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        out += t
        i += 1
    return out[:L]

all4 = b"".join(SID[p] for p in (4433, 4434, 4435, 4436))
combos = {
    "hkdf(all4, pol)": hkdf(all4, pol, b""),
    "hkdf(all4, pol, case)": hkdf(all4, pol, case_id),
    "hkdf(all4, b'', pol)": hkdf(all4, b"", pol),
}
for name, k in combos.items():
    for aad in (b"", case_id, schema):
        try:
            c = AES.new(k, AES.MODE_GCM, nonce=nonce[:12])
            if aad:
                c.update(aad)
            print(f"*** HIT {name}:", c.decrypt_and_verify(ct[:-16], ct[-16:]))
        except Exception:
            pass
print("(c) HKDF combos: no")

# ---- (d) is policy_digest = sha256 of the DEK or of the flag?
print("\n(d) sanity: policy_digest bytes look random:", pol.hex())
