#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-channel session identifiers (8 bytes, identical request/response):
   4433: 57 c8 9a ee d3 b5 f9 69
   4434: d3 b4 18 65 ff 85 5c 2e
   4435: 60 5f a9 e6 79 48 3f 82
   4436: db 86 33 57 6e fa 53 45
Try every combination of these as key material (direct, sorted, with/without
the 3-byte index bytes, hashed) against the vault GCM."""
import base64, hashlib, json, itertools
from pathlib import Path

from Crypto.Cipher import AES

V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
j = json.loads(V.read_text(encoding="utf-8"))
main_ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
hp_ct = base64.b64decode(j["hpke"]["ciphertext_b64"])
enc = base64.b64decode(j["hpke"]["enc_b64"])
case_id = j["case_id"].encode()
schema = j["schema"].encode()
pol = bytes.fromhex(j["policy_digest_sha256"])

SID = {
    4433: bytes.fromhex("57c89aeed3b5f969"),
    4434: bytes.fromhex("d3b41865ff855c2e"),
    4435: bytes.fromhex("605fa9e679483f82"),
    4436: bytes.fromhex("db8633576efa5345"),
}
IDX = {
    4433: bytes.fromhex("0062aa"),
    4434: bytes.fromhex("010894"),
    4435: bytes.fromhex("02cd07"),
    4436: bytes.fromhex("03a513"),
}

cands = {}
for port in SID:
    s = SID[port]
    cands[f"sid{port}"] = s
    cands[f"sha256(sid{port})"] = hashlib.sha256(s).digest()
    cands[f"sid{port}*4"] = (s * 4)[:32]
    cands[f"sha256(sid{port}+case)"] = hashlib.sha256(s + case_id).digest()
    cands[f"sha256(case+sid{port})"] = hashlib.sha256(case_id + s).digest()
    cands[f"sha256(sid{port}+schema)"] = hashlib.sha256(s + schema).digest()
    # XOR with the 3-byte index repeated
    x = bytes(a ^ b for a, b in zip((s * 3)[:24], (IDX[port] * 8)[:24]))
    cands[f"sid{port}^idx"] = x
    cands[f"sha256(sid{port}^idx)"] = hashlib.sha256(x).digest()

# all four sids together
all4 = b"".join(SID[p] for p in (4433, 4434, 4435, 4436))
cands["all4"] = all4
cands["sha256(all4)"] = hashlib.sha256(all4).digest()
cands["sha256(all4+case)"] = hashlib.sha256(all4 + case_id).digest()
cands["sha256(case+all4)"] = hashlib.sha256(case_id + all4).digest()
cands["sha256(all4+pol)"] = hashlib.sha256(all4 + pol).digest()
cands["sha256(pol+all4)"] = hashlib.sha256(pol + all4).digest()
cands["sha256(all4^case)"] = hashlib.sha256(
    bytes(a ^ b for a, b in zip(all4, (case_id * 4)[:32]))).digest()

# xor-fold the four sids
fold = bytes(SID[4433])
for p in (4434, 4435, 4436):
    fold = bytes(a ^ b for a, b in zip(fold, SID[p]))
cands["xor4"] = fold
cands["sha256(xor4)"] = hashlib.sha256(fold).digest()
cands["xor4*4"] = (fold * 4)[:32]

print(f"[*] {len(cands)} candidates")

def gtry(key, ct, label, aads):
    if len(key) not in (16, 24, 32):
        return []
    out = []
    for n in (nonce, nonce[:12], b"\0" * 12):
        for aad in aads:
            try:
                c = AES.new(key, AES.MODE_GCM, nonce=n[:12])
                if aad:
                    c.update(aad)
                out.append((label, "main", n.hex()[:8], aad, c.decrypt_and_verify(ct[:-16], ct[-16:])))
            except Exception:
                pass
    return out

aads = [b"", case_id, schema, case_id + schema, schema + case_id, pol]
hits = []
for name, k in cands.items():
    hits += gtry(k, main_ct, name, aads)
    hits += gtry(k, hp_ct, "HP:" + name, aads)

if hits:
    for h in hits:
        print(f"\n*** HIT {h[0]} [{h[1]}] nonce={h[2]} aad={h[3]!r} -> {h[4]!r}")
else:
    print("[-] no hit")

# Also: 8-byte sids concatenated to 32 with many paddings
print("\n[*] explicit check: is any sid equal to enc or part of it?")
for p, s in SID.items():
    print(f"   sid{p} == enc? {s == enc}   in enc? {s in enc}   in hp_ct? {s in hp_ct}")
    print(f"   idx{p} in enc? {IDX[p] in enc}")
