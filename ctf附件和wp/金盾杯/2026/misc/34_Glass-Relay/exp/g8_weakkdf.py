#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Try to decrypt the main GCM ciphertext with DEK candidates derived from the
metadata (weak-KDF hypothesis). AES-GCM authenticates, so a wrong key is
detected with certainty."""
import base64, hashlib, hmac, json, itertools
from pathlib import Path

from Crypto.Cipher import AES, ChaCha20_Poly1305

V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
j = json.loads(V.read_text(encoding="utf-8"))

ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp_ct = base64.b64decode(j["hpke"]["ciphertext_b64"])
pol = bytes.fromhex(j["policy_digest_sha256"])
case_id = j["case_id"]
schema = j["schema"]

print(f"ct={len(ct)} nonce={len(nonce)} enc={len(enc)} hp_ct={len(hp_ct)}")


def try_gcm(key, nonce, ct, label, aad=b""):
    if len(key) not in (16, 24, 32):
        return None
    try:
        c = AES.new(key, AES.MODE_GCM, nonce=nonce[:12])
        if aad:
            c.update(aad)
        pt = c.decrypt_and_verify(ct[:-16], ct[-16:])
        return (label, "AES-GCM", pt)
    except Exception:
        return None


def try_chacha(key, nonce, ct, label, aad=b""):
    if len(key) != 32:
        return None
    try:
        c = ChaCha20_Poly1305.new(key=key, nonce=nonce[:12])
        if aad:
            c.update(aad)
        pt = c.decrypt_and_verify(ct[:-16], ct[-16:])
        return (label, "CHACHA", pt)
    except Exception:
        return None


def cand_keys():
    out = {}
    bases = {
        "case_id": case_id.encode(),
        "schema": schema.encode(),
        "pol_hex": j["policy_digest_sha256"].encode(),
        "cid+schema": (case_id + schema).encode(),
        "schema+cid": (schema + case_id).encode(),
        "cid:schema": (case_id + ":" + schema).encode(),
        "cid/schema": (case_id + "/" + schema).encode(),
        "schema:cid": (schema + ":" + case_id).encode(),
        "cid-pol": case_id.encode() + pol,
        "pol": pol,
    }
    for name, b in bases.items():
        out[f"sha256({name})"] = hashlib.sha256(b).digest()
        out[f"sha256^2({name})"] = hashlib.sha256(hashlib.sha256(b).digest()).digest()
        out[f"raw32({name})"] = (b + b"\0" * 32)[:32]
        if len(b) >= 32:
            out[f"first32({name})"] = b[:32]
            out[f"last32({name})"] = b[-32:]
    # direct blobs
    out["enc"] = enc
    out["hp_ct[:32]"] = hp_ct[:32]
    out["hp_ct[-32:]"] = hp_ct[-32:]
    return out


hits = []
keys = cand_keys()
print(f"[*] {len(keys)} candidate DEKs")
for name, k in keys.items():
    for ncur in (nonce, nonce[:12], b"\0" * 12, b"\0" * 16, enc[:12]):
        for aad in (b"", case_id.encode(), schema.encode(),
                    case_id.encode() + schema.encode()):
            r = try_gcm(k, ncur, ct, f"{name}|nonce={ncur.hex()[:8]}|aad={aad[:8]!r}", aad)
            if r:
                hits.append(r)
            r = try_chacha(k, ncur, ct, f"{name}|nonce={ncur.hex()[:8]}|aad={aad[:8]!r}", aad)
            if r:
                hits.append(r)
    # also try hp_ct as the payload with same key
    for ncur in (nonce, nonce[:12], b"\0" * 12):
        r = try_gcm(k, ncur, hp_ct, f"HP:{name}|nonce={ncur.hex()[:8]}")
        if r:
            hits.append(r)

if hits:
    for h in hits:
        print(f"\n*** HIT {h[0]} [{h[1]}] -> {h[2]!r}")
else:
    print("[-] no hit: DEK is not derivable from metadata alone")

# ---- also: does the 48-byte hpke ct look like AES-KW (RFC 3394) of 32 bytes?
# AES-KW of 32-byte key -> 40 bytes. AES-KWP with 32 bytes -> 40. Neither is 48.
print(f"\n[*] hpke ct 48B: AES-KW(32B)=40B, so 48B => GCM(32B plaintext)+16B tag")
print(f"[*] main ct {len(ct)}B => {len(ct)-16}B plaintext if GCM")
