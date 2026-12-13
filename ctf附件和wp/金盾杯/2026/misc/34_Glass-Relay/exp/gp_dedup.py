#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deduplicate each channel (drop exact retransmissions) and re-measure.
If the remaining stream is still high-entropy, the payloads are genuinely
encrypted. If dedup reveals structure, we win."""
import json
from collections import defaultdict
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


flows = defaultdict(list)
for u in udp:
    client = u["sp"] if u["sp"] != 443 else u["dp"]
    direction = "S2C" if u["sp"] == 443 else "C2S"
    r = split(u["data"])
    if r:
        flows[(client, direction)].append((u["ts"], r[0], r[1]))
for k in flows:
    flows[k].sort()

total_raw = 0
total_ded = 0
for k in sorted(flows):
    seq = [pl for _t, _b, pl in flows[k]]
    seen = set()
    ded = []
    for pl in seq:
        if pl in seen:
            continue
        seen.add(pl)
        ded.append(pl)
    total_raw += len(seq)
    total_ded += len(ded)
    blob = b"".join(ded)
    a = np.frombuffer(blob[:20000], dtype=np.uint8)
    c = np.bincount(a, minlength=256)
    p = c[c > 0] / len(a)
    e = -(p * np.log2(p)).sum()
    print(f"{k}: {len(seq)} -> {len(ded)} unique, {len(blob)} bytes, entropy {e:.3f}")

print(f"\n[*] total {total_raw} -> {total_ded} unique payloads")

# THE KEY QUESTION: are the *deduped* payload bodies still unique-but-random,
# or do any two payloads share a long prefix? A shared prefix would mean a
# fixed header we can read.
print("\n[*] longest common prefixes between payloads (same flow):")
for k in sorted(flows):
    seq = [pl for _t, _b, pl in flows[k]]
    uniq = list(dict.fromkeys(seq))
    best = (0, None)
    for i in range(min(len(uniq), 400)):
        for j in range(i + 1, min(len(uniq), 400)):
            a1, a2 = uniq[i], uniq[j]
            n = 0
            while n < min(len(a1), len(a2)) and a1[n] == a2[n]:
                n += 1
            if n > best[0]:
                best = (n, (i, j))
    print(f"   {k}: longest common prefix {best[0]} bytes")
