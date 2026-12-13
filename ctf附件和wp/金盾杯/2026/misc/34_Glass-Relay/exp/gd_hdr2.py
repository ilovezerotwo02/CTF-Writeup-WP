#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The UDP header byte0 varies. Look at what it encodes — maybe a message type
or a chunk index. Also compare the four relay channels for a shared secret."""
import json, struct
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

MAGIC = bytes.fromhex("827247b4223342")
print(f"[*] magic = {MAGIC.hex()} ({len(MAGIC)} bytes)")

# header: [b0][8-byte magic] then payload
def split(d):
    if len(d) < 8 or d[1:8] != MAGIC:
        return None
    return d[0], d[8:]

bad = 0
ok = 0
lens = Counter()
b0s = Counter()
for u in udp:
    r = split(u["data"])
    if not r:
        bad += 1
        continue
    ok += 1
    b0, pl = r
    lens[len(pl)] += 1
    b0s[b0] += 1
print(f"[*] {ok} packets match [b0|magic|payload], {bad} do not")
print(f"[*] payload lengths: {sorted(lens.items())[:20]} ...")
print(f"[*] b0 values: {len(b0s)} distinct, range {min(b0s)}..{max(b0s)}")

# Is b0 = payload length + something?
pairs = Counter()
for u in udp:
    r = split(u["data"])
    if r:
        pairs[(r[0], len(r[1]))] += 1
print("\n[*] (b0, payload_len) pairs:")
for k, v in sorted(pairs.items())[:25]:
    print(f"    b0={k[0]:3d} ({k[0]:#04x})  len={k[1]:3d}  x{v}")

# check b0 - len
d = Counter((b0 - ln) for (b0, ln) in pairs)
print(f"\n[*] (b0 - len) distribution: {sorted(d.items())[:15]}")

# Collect a full reassembled stream per direction in arrival order
flows = defaultdict(list)
for u in udp:
    client = u["sp"] if u["sp"] != 443 else u["dp"]
    direction = "S2C" if u["sp"] == 443 else "C2S"
    flows[(client, direction)].append(u)

print("\n[*] per-flow payload sizes and first bytes:")
for k in sorted(flows):
    fl = flows[k]
    pls = [split(u["data"])[1] for u in fl if split(u["data"])]
    tot = sum(len(p) for p in pls)
    print(f"   {k}: {len(pls)} payloads, {tot} bytes")
    if pls:
        print(f"       first: {pls[0][:24].hex()}")
        print(f"       last : {pls[-1][:24].hex()}")
