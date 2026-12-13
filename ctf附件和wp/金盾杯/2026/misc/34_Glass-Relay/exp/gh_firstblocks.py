#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The first C2S packet on each relay carries a 32-byte block. The 3 bytes after
0x96 are 0x00/0x01/0x02/0x03 + a shared suffix. Concatenate the four 32-byte
blocks and treat the result as candidate key material."""
import base64, hashlib, json
from pathlib import Path
from collections import defaultdict

from Crypto.Cipher import AES

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

MAGIC = bytes.fromhex("827247b4223342")


def split(d):
    if len(d) < 8 or d[1:8] != MAGIC:
        return None
    return d[0], d[8:]


V = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault")
j = json.loads(V.read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp_ct = base64.b64decode(j["hpke"]["ciphertext_b64"])
main_ct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
case_id = j["case_id"].encode()
schema = j["schema"].encode()
pol = bytes.fromhex(j["policy_digest_sha256"])

flows = defaultdict(list)
for u in udp:
    client = u["sp"] if u["sp"] != 443 else u["dp"]
    direction = "S2C" if u["sp"] == 443 else "C2S"
    r = split(u["data"])
    if r:
        flows[(client, direction)].append((u["ts"], r[0], r[1]))
for k in flows:
    flows[k].sort()

# gather the 32-byte first blocks
blocks = {}
for port in (4433, 4434, 4435, 4436):
    ts, b0, pl = flows[(port, "C2S")][0]
    blocks[port] = pl
    print(f"{port}: len={len(pl)} {pl.hex()}")
    print(f"        after 0x96: {pl[1:4].hex()}  rest {pl[9:].hex()}")

flat = b"".join(blocks[p] for p in (4433, 4434, 4435, 4436))
print(f"\n[*] concatenated first blocks: {len(flat)} bytes")
print(f"    {flat.hex()}")

# Also strip the 9-byte prefix from each and concat the 23-byte tails
tails = b"".join(blocks[p][9:] for p in (4433, 4434, 4435, 4436))
print(f"[*] concatenated tails: {len(tails)} bytes  {tails.hex()}")


def try_all(key, label):
    out = []
    if len(key) not in (16, 24, 32):
        return out
    for n in (nonce, nonce[:12], b"\0" * 12):
        for aad in (b"", case_id, schema, case_id + schema):
            try:
                c = AES.new(key, AES.MODE_GCM, nonce=n[:12])
                if aad:
                    c.update(aad)
                pt = c.decrypt_and_verify(main_ct[:-16], main_ct[-16:])
                out.append((label, n.hex(), aad, pt))
            except Exception:
                pass
    return out


print("\n[*] trying concatenations as AES-GCM keys")
cands = {
    "flat[:32]": flat[:32],
    "flat[9:9+32]": flat[9:41],
    "tails[:32]": tails[:32],
    "sha256(flat)": hashlib.sha256(flat).digest(),
    "sha256(tails)": hashlib.sha256(tails).digest(),
    "sha256(tails+case)": hashlib.sha256(tails + case_id).digest(),
    "sha256(case+tails)": hashlib.sha256(case_id + tails).digest(),
    "sha256(pol+tails)": hashlib.sha256(pol + tails).digest(),
    "sha256(tails+schema)": hashlib.sha256(tails + schema).digest(),
}
hits = []
for name, k in cands.items():
    hits += try_all(k, name)
if hits:
    for h in hits:
        print(f"*** HIT {h[0]} nonce={h[1]} aad={h[2]!r} -> {h[3]!r}")
else:
    print("[-] nothing")

# Also: the 4 blocks may be 4 RSA/shamir shares. Print them as ints.
print("\n[*] blocks as big ints:")
for p in (4433, 4434, 4435, 4436):
    print(f"  {p}: {int.from_bytes(blocks[p],'big'):#066x}")
