#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""All payloads start with 0x96. Examine that field: it looks like a 8-byte
'nonce/counter'. Then the rest is ciphertext. Test for a *shared* keystream:
if all relays use the same stream cipher key, identical plaintext prefixes
would produce identical ciphertext prefixes at the same keystream offset."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

MAGIC = bytes.fromhex("827247b4223342")


def split(d):
    if len(d) < 8 or d[1:8] != MAGIC:
        return None
    return d[0], d[8:]


# The field after 0x96: byte8 fixed 0x96, bytes 9..16 vary
print("[*] payload[0] values:", Counter(split(u['data'])[1][0] for u in udp if split(u['data'])).most_common(5))

# Check the 8 bytes after 0x96: monotonic? same across flows?
vals = []
for u in udp:
    r = split(u["data"])
    if r:
        vals.append(int.from_bytes(r[1][1:9], "big"))
vals.sort()
print(f"[*] 8-byte counter range: {vals[0]:#018x} .. {vals[-1]:#018x}")
print(f"[*] distinct: {len(set(vals))} of {len(vals)}")

# per flow: are these increasing over time?
flows = defaultdict(list)
for u in udp:
    client = u["sp"] if u["sp"] != 443 else u["dp"]
    direction = "S2C" if u["sp"] == 443 else "C2S"
    r = split(u["data"])
    if r:
        flows[(client, direction)].append((u["ts"], int.from_bytes(r[1][1:9], "big")))

print("\n[*] per-flow counter monotonicity:")
for k in sorted(flows):
    fl = sorted(flows[k])
    seq = [c for _, c in fl]
    inc = sum(1 for a, b in zip(seq, seq[1:]) if b > a)
    print(f"   {k}: n={len(seq)} increasing={inc}/{len(seq)-1} "
          f"first={seq[0]:#018x} last={seq[-1]:#018x}")

# Bigrams of the ciphertext body: if a constant keystream were XORed with a
# highly structured plaintext we'd see bias. Check byte 9.. end entropy.
bodies = []
for u in udp:
    r = split(u["data"])
    if r and len(r[1]) > 9:
        bodies.append(r[1][9:])
flat = b"".join(bodies)[:60000]
a = np.frombuffer(flat, dtype=np.uint8)
c = np.bincount(a, minlength=256)
p = c[c > 0] / len(a)
print(f"\n[*] body entropy {-(p*np.log2(p)).sum():.4f}, len {len(flat)}")

# are there any repeated 8-byte blocks across the capture?
print("\n[*] searching for repeated 8-byte blocks in bodies (ECB-like leakage):")
seen = defaultdict(int)
for i, b in enumerate(bodies):
    for off in range(0, len(b) - 8 + 1, 1):
        seen[b[off:off + 8]] += 1
rep = {k: v for k, v in seen.items() if v > 2}
print(f"    {len(rep)} blocks repeat >2 times (of {len(seen)} distinct)")
for k, v in sorted(rep.items(), key=lambda kv: -kv[1])[:10]:
    print(f"      {k.hex()} x{v}")
