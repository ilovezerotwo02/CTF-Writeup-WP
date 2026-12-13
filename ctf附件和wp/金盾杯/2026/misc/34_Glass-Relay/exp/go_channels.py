#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reassemble each relay channel in pure arrival order and dump it, then look
for ANY structure: repeated blocks, embedded key, ASCII, or a plaintext header
at the very start of the channel."""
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

print("[*] FULL channel dumps (payload hex, in arrival order), first 30 each:")
for k in sorted(flows):
    print(f"\n=== {k} ({len(flows[k])} payloads)")
    for ts, b0, pl in flows[k][:30]:
        print(f"  {b0:#04x} {pl.hex()}")

# concatenate and save
for k in sorted(flows):
    blob = b"".join(pl for _t, _b, pl in flows[k])
    name = f"ch_{k[0]}_{k[1]}.bin"
    (HERE / name).write_bytes(blob)
    a = np.frombuffer(blob[:20000], dtype=np.uint8)
    c = np.bincount(a, minlength=256)
    p = c[c > 0] / len(a)
    e = -(p * np.log2(p)).sum()
    print(f"[*] {name}: {len(blob)} bytes, entropy {e:.3f}")
    # repeated 16-byte blocks?
    seen = defaultdict(int)
    for i in range(len(blob) - 16):
        seen[blob[i:i + 16]] += 1
    rep = sum(1 for v in seen.values() if v > 1)
    print(f"     distinct 16B blocks {len(seen)}, repeated {rep}")
