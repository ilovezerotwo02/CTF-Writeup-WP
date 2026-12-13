#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Search the UDP channel for a repeating 32-byte or 16-byte structure that
could be a key being relayed, and test whether the payload is even encrypted
by checking inter-packet similarity."""
import json
from collections import Counter
from pathlib import Path
import hashlib

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

# header = 9 bytes (b0 + 8-byte magic)
HDR = 9
def payload(u):
    d = u["data"]
    return d[HDR:]

fl = [u for u in udp if u["sp"] == 443 and u["dp"] == 4434]
fl.sort(key=lambda x: x["ts"])
print(f"[*] server->4434 packets: {len(fl)}")
lens = Counter(len(u["data"]) for u in fl)
print(f"[*] lengths: {dict(lens)}")

# do payloads repeat anywhere?
pays = [payload(u) for u in fl]
uniq = set(pays)
print(f"[*] {len(uniq)} unique payloads out of {len(pays)}")

# Check if the payload is a stream: concatenate and look for structure
stream = b"".join(pays)
print(f"[*] concatenated stream {len(stream)} bytes, entropy check next")

import numpy as np
arr = np.frombuffer(stream[:20000], dtype=np.uint8)
c = np.bincount(arr, minlength=256)
p = c[c > 0] / len(arr)
ent = -(p * np.log2(p)).sum()
print(f"[*] stream entropy = {ent:.4f} bits/byte")
bits = np.unpackbits(arr)
print(f"[*] bit ones = {bits.mean():.4f}")

# look for the case_id or policy digest or enc bytes reused anywhere
targets = {
    "case_id": b"gr-fe261adef296b5536779",
    "schema": b"glass-relay-threshold-vault-v6",
}
for name, t in targets.items():
    pos = stream.find(t)
    print(f"[*] {name} in stream: {pos}")

# search all flows for the vault's enc / hp_ct bytes
import base64
j = json.loads(Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\flag.vault").read_text(encoding="utf-8"))
enc = base64.b64decode(j["hpke"]["enc_b64"])
hp = base64.b64decode(j["hpke"]["ciphertext_b64"])
mainct = base64.b64decode(j["ciphertext_b64"])
nonce = base64.b64decode(j["nonce_b64"])
for name, blob in (("enc", enc), ("hp_ct", hp), ("main_ct", mainct), ("nonce", nonce)):
    for cut in (8, 6, 4):
        for i in range(0, len(blob) - cut + 1):
            sub = blob[i:i + cut]
            if len(sub) < 4:
                continue
            found = [k for k, u in enumerate(udp) if sub in u["data"]]
            if found:
                print(f"[*] {name}[{i}:{i+cut}] found in {len(found)} packets")
                break

# entropy per direction over ALL flows to see which are encrypted
print("\n[*] per-flow payload entropy:")
from collections import defaultdict
flows = defaultdict(list)
for u in udp:
    client = u["sp"] if u["sp"] != 443 else u["dp"]
    d = "S2C" if u["sp"] == 443 else "C2S"
    flows[(client, d)].append(payload(u))
for k in sorted(flows):
    s = b"".join(flows[k])
    if len(s) < 100:
        continue
    a = np.frombuffer(s, dtype=np.uint8)
    c = np.bincount(a, minlength=256)
    p = c[c > 0] / len(a)
    e = -(p * np.log2(p)).sum()
    print(f"   {k}: {len(s)} bytes entropy {e:.3f}")
