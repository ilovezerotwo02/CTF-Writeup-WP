#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HPKE brute: try the vault's X25519 HPKE open with candidate recipient
private keys harvested from every 32-byte window in the capture.

HPKE base mode (RFC 9180), KEM=DHKEM(X25519, HKDF-SHA256), KDF=HKDF-SHA256,
AEAD=AES-256-GCM, info="" (try several), aad="".
"""
import base64, hashlib, hmac, json, sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey, X25519PublicKey)
from cryptography.hazmat.primitives import serialization
from Crypto.Cipher import AES

V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
j = json.loads(V.read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp_ct = base64.b64decode(j["hpke"]["ciphertext_b64"])
main_ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
case_id = j["case_id"]
schema = j["schema"]
pol_hex = j["policy_digest_sha256"]

# HPKE suites to try
# KEM 0x0020 = DHKEM(X25519, HKDF-SHA256)
# KDF 0x0001 = HKDF-SHA256, AEAD 0x0002 = AES-256-GCM
KEM_ID = 0x0020
KDF_ID = 0x0001
AEAD_ID = 0x0002


def hkdf_extract(salt, ikm):
    if salt is None:
        salt = b"\0" * 32
    return hmac.new(salt, ikm, hashlib.sha256).digest()


def hkdf_expand(prk, info, L):
    out = b""
    t = b""
    i = 1
    while len(out) < L:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        out += t
        i += 1
    return out[:L]


def labeled_extract(suite_id, salt, label, ikm):
    prefix = b"HPKE-v1"
    return hkdf_extract(salt, prefix + suite_id + label + ikm)


def labeled_expand(suite_id, prk, label, info, L):
    prefix = b"HPKE-v1"
    return hkdf_expand(prk, prefix + suite_id + label + info, L)


def build_suite_id():
    return b"HPKE" + KEM_ID.to_bytes(2, "big") + KDF_ID.to_bytes(2, "big") \
           + AEAD_ID.to_bytes(2, "big")


SUITE = build_suite_id()


def hpke_open(priv_bytes, enc, ct, info=b"", aad=b"", mode=0):
    """mode 0 = base, 1 = psk (needs psk), 2 = auth."""
    try:
        sk = X25519PrivateKey.from_private_bytes(priv_bytes)
    except Exception:
        return None
    try:
        pk = X25519PublicKey.from_public_bytes(enc)
    except Exception:
        return None
    try:
        dh = sk.exchange(pk)
    except Exception:
        return None

    pkR = sk.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)

    kem_suite = b"KEM" + KEM_ID.to_bytes(2, "big")
    eae_prk = labeled_extract(kem_suite, b"", b"eae_prk", dh + enc + pkR)
    shared_secret = labeled_expand(kem_suite, eae_prk, b"shared_secret", b"", 32)

    # key schedule (base mode)
    psk_id_hash = labeled_extract(SUITE, b"", b"psk_id_hash", b"")
    info_hash = labeled_extract(SUITE, b"", b"info_hash", info)
    ks_context = bytes([mode]) + psk_id_hash + info_hash

    secret = labeled_extract(SUITE, shared_secret, b"secret", b"")
    key = labeled_expand(SUITE, secret, b"key", ks_context, 32)
    base_nonce = labeled_expand(SUITE, secret, b"base_nonce", ks_context, 12)
    exp = labeled_expand(SUITE, secret, b"exp", ks_context, 32)

    try:
        c = AES.new(key, AES.MODE_GCM, nonce=base_nonce)
        if aad:
            c.update(aad)
        pt = c.decrypt_and_verify(ct[:-16], ct[-16:])
        return pt
    except Exception:
        return None


def harvest_privkeys():
    """Every 32-byte window of every blob we have, as candidate X25519 sk."""
    cands = {}
    blobs = {}
    for p in HERE_BLOBS:
        if p.exists():
            blobs[p.name] = p.read_bytes()
    # also raw pcap windows (subsampled)
    import struct
    return blobs


HERE = Path(__file__).parent
HERE_BLOBS = [
    HERE / "s_10_159_175_24_27793.bin",
    HERE / "s_198_51_100_22_443.bin",
    HERE / "ble_7fe8b2db.bin",
    HERE / "ble_7fe8b2df.bin",
]


def main():
    print(f"enc={len(enc)} hp_ct={len(hp_ct)} main_ct={len(main_ct)}")

    infos = [b"", case_id.encode(), schema.encode(),
             case_id.encode() + schema.encode(),
             (case_id + ":" + schema).encode(),
             bytes.fromhex(pol_hex)]

    blobs = harvest_privkeys()
    print(f"[*] blobs: {[(k, len(v)) for k, v in blobs.items()]}")

    tested = 0
    hits = []
    for bname, data in blobs.items():
        # step through 32-byte windows
        for off in range(0, max(1, len(data) - 32 + 1), 1):
            sk = data[off:off + 32]
            if len(sk) != 32 or sk == b"\0" * 32:
                continue
            for info in infos:
                for aad in (b"", case_id.encode(), schema.encode()):
                    pt = hpke_open(sk, enc, hp_ct, info, aad)
                    tested += 1
                    if pt is not None:
                        hits.append((bname, off, info, aad, pt))
                        print(f"*** HIT {bname}@{off} info={info!r} -> {pt!r}")
            if tested % 200000 == 0:
                print(f"    ...{tested} tested", flush=True)
            if len(data) > 400000 and off > 200000:
                break
    print(f"[*] {tested} HPKE opens tried, {len(hits)} hits")

    # if we recovered a DEK, open the main ciphertext
    for bname, off, info, aad, dek in hits:
        if len(dek) == 32:
            for n in (nonce, nonce[:12]):
                for a2 in (b"", case_id.encode(), schema.encode()):
                    try:
                        c = AES.new(dek, AES.MODE_GCM, nonce=n[:12])
                        if a2:
                            c.update(a2)
                        pt = c.decrypt_and_verify(main_ct[:-16], main_ct[-16:])
                        print(f"\n=== FLAG === {pt!r}")
                        return
                    except Exception:
                        pass


if __name__ == "__main__":
    main()
