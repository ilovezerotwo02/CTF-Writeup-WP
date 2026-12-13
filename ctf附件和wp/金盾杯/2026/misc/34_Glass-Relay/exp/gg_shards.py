#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Look for a shared shard structure across the 4 relay channels: same-length
first messages, common prefixes, or a fixed-size header carrying (shard_idx)."""
import json
from collections import Counter, defaultdict
from pathlib import Path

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

for k in sorted(flows):
    flows[k].sort()

print("[*] first 3 payloads of each flow:")
for k in sorted(flows):
    print(f"\n  {k}:")
    for ts, b0, pl in flows[k][:3]:
        print(f"    b0={b0:#04x} len={len(pl)} {pl[:32].hex()}")

# compare the very first payload across the 4 clients (C2S)
print("\n[*] FIRST C2S payload bytes across clients:")
for port in (4433, 4434, 4435, 4436):
    ts, b0, pl = flows[(port, "C2S")][0]
    print(f"  {port}: b0={b0:#04x} {pl.hex()}")

print("\n[*] FIRST S2C payload bytes across clients:")
for port in (4433, 4434, 4435, 4436):
    ts, b0, pl = flows[(port, "S2C")][0]
    print(f"  {port}: b0={b0:#04x} {pl.hex()}")

# longest payloads (maybe a key is sent once in a big packet)
print("\n[*] 12 longest payloads overall:")
allp = []
for k in flows:
    for ts, b0, pl in flows[k]:
        allp.append((len(pl), k, ts, pl))
allp.sort(reverse=True)
for ln, k, ts, pl in allp[:12]:
    print(f"  len={ln} {k} {pl[:28].hex()}")

# any payload whose length is 32 or 48 (key-sized)?
print("\n[*] payloads with length in {32, 48, 64}:")
for ln, k, ts, pl in allp:
    if ln in (32, 48, 64):
        print(f"  len={ln} {k} {pl.hex()}")
