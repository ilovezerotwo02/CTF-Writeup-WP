#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fast HPKE brute: treat every 32-byte window in the capture as an X25519
private key and try to open the vault's HPKE ciphertext.

Optimisation: the DH is the expensive part but unavoidable. We cut the work by
(a) trying only the fixed info variants that matter, (b) using libsodium-style
raw X25519 via `cryptography`, (c) running the 4 relay payload streams plus the
raw pcap body, and (d) parallelising across processes.

IPv6/self-test first: verify hpke_open works by generating our own keypair.
"""
import base64, hashlib, hmac, json, os, sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey, X25519PublicKey)
from cryptography.hazmat.primitives import serialization
from Crypto.Cipher import AES

HERE = Path(__file__).parent
V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
j = json.loads(V.read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp_ct = base64.b64decode(j["hpke"]["ciphertext_b64"])
main_ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
case_id = j["case_id"].encode()
schema = j["schema"].encode()

KEM_ID, KDF_ID, AEAD_ID = 0x0020, 0x0001, 0x0002
SUITE = b"HPKE" + KEM_ID.to_bytes(2, "big") + KDF_ID.to_bytes(2, "big") \
        + AEAD_ID.to_bytes(2, "big")
KEM_SUITE = b"KEM" + KEM_ID.to_bytes(2, "big")


def hkdf_extract(salt, ikm):
    return hmac.new(salt or b"\0" * 32, ikm, hashlib.sha256).digest()


def hkdf_expand(prk, info, L):
    out, t, i = b"", b"", 1
    while len(out) < L:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        out += t
        i += 1
    return out[:L]


def labeled_extract(salt, label, ikm):
    return hkdf_extract(salt, b"HPKE-v1" + SUITE + label + ikm)


def labeled_expand(prk, label, info, L):
    return hkdf_expand(prk, b"HPKE-v1" + SUITE + label + info, L)


def kem_extract(salt, label, ikm):
    return hkdf_extract(salt, b"HPKE-v1" + KEM_SUITE + label + ikm)


def kem_expand(prk, label, info, L):
    return hkdf_expand(prk, b"HPKE-v1" + KEM_SUITE + label + info, L)


def hpke_open(sk_bytes, enc, ct, info=b"", aad=b"", psk=None, psk_id=b"", mode=0):
    if len(sk_bytes) != 32 or sk_bytes == b"\0" * 32:
        return None
    try:
        sk = X25519PrivateKey.from_private_bytes(sk_bytes)
        pk = X25519PublicKey.from_public_bytes(enc)
        dh = sk.exchange(pk)
    except Exception:
        return None
    if dh == b"\0" * 32:
        return None
    pkR = sk.public_key().public_bytes(serialization.Encoding.Raw,
                                       serialization.PublicFormat.Raw)
    eae_prk = kem_extract(b"", b"eae_prk", dh + enc + pkR)
    shared = kem_expand(eae_prk, b"shared_secret", b"", 32)

    psk_id_hash = labeled_extract(b"", b"psk_id_hash", psk_id)
    info_hash = labeled_extract(b"", b"info_hash", info)
    ks_context = bytes([mode]) + psk_id_hash + info_hash
    if psk is None:
        secret = labeled_extract(shared, b"secret", b"")
    else:
        secret = labeled_extract(shared, b"secret", psk)
    key = labeled_expand(secret, b"key", ks_context, 32)
    base_nonce = labeled_expand(secret, b"base_nonce", ks_context, 12)
    try:
        c = AES.new(key, AES.MODE_GCM, nonce=base_nonce)
        if aad:
            c.update(aad)
        return c.decrypt_and_verify(ct[:-16], ct[-16:])
    except Exception:
        return None


def selftest():
    """Make our own HPKE message and confirm we can open it."""
    skR = X25519PrivateKey.generate()
    skRb = skR.private_bytes(serialization.Encoding.Raw,
                             serialization.PrivateFormat.Raw,
                             serialization.NoEncryption())
    pkR = skR.public_key().public_bytes(serialization.Encoding.Raw,
                                        serialization.PublicFormat.Raw)
    skE = X25519PrivateKey.generate()
    encE = skE.public_key().public_bytes(serialization.Encoding.Raw,
                                         serialization.PublicFormat.Raw)
    dh = skE.exchange(X25519PublicKey.from_public_bytes(pkR))
    eae_prk = kem_extract(b"", b"eae_prk", dh + encE + pkR)
    shared = kem_expand(eae_prk, b"shared_secret", b"", 32)
    ks_context = bytes([0]) + labeled_extract(b"", b"psk_id_hash", b"") \
        + labeled_extract(b"", b"info_hash", b"")
    secret = labeled_extract(shared, b"secret", b"")
    key = labeled_expand(secret, b"key", ks_context, 32)
    bn = labeled_expand(secret, b"base_nonce", ks_context, 12)
    c = AES.new(key, AES.MODE_GCM, nonce=bn)
    ct, tag = c.encrypt_and_digest(b"hello hpke self test")
    got = hpke_open(skRb, encE, ct + tag)
    print(f"[*] HPKE self-test: {'PASS' if got == b'hello hpke self test' else 'FAIL'} ({got!r})")
    return got == b"hello hpke self test"


def gather_sources():
    """Byte sources to mine 32-byte windows from."""
    srcs = {}
    for p in sorted(HERE.glob("*.bin")):
        srcs[p.name] = p.read_bytes()
    # the UDP payload stream (dedup) from udp.json
    uj = HERE / "udp.json"
    if uj.exists():
        udp = json.loads(uj.read_text(encoding="utf-8"))
        blob = b"".join(bytes.fromhex(u["hex"]) for u in udp)
        srcs["udp_all"] = blob
    return srcs


def main():
    if not selftest():
        return 1
    infos = [b"", case_id, schema, case_id + schema,
             case_id + b":" + schema, schema + b":" + case_id]
    srcs = gather_sources()
    print(f"[*] sources: {[(k, len(v)) for k, v in srcs.items()]}")

    total = 0
    for name, data in srcs.items():
        n = len(data) - 32 + 1
        if n <= 0:
            continue
        print(f"[*] {name}: {n} windows", flush=True)
        for off in range(n):
            sk = data[off:off + 32]
            for info in infos:
                pt = hpke_open(sk, enc, hp_ct, info)
                total += 1
                if pt is not None:
                    print(f"\n*** HPKE HIT {name}@{off} info={info!r} -> {pt.hex()}")
                    if len(pt) == 32:
                        for aad in (b"", case_id, schema):
                            try:
                                c = AES.new(pt, AES.MODE_GCM, nonce=nonce[:12])
                                if aad:
                                    c.update(aad)
                                flag = c.decrypt_and_verify(main_ct[:-16], main_ct[-16:])
                                print(f"*** FLAG = {flag!r}")
                                return 0
                            except Exception:
                                pass
        print(f"    done, {total} opens so far", flush=True)
    print(f"[*] {total} HPKE opens, no hit")
    return 2


if __name__ == "__main__":
    sys.exit(main())
