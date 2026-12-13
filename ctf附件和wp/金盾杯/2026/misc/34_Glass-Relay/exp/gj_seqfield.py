#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 8-byte field after the magic in the UDP header: 3058 packets, 2442
distinct -> it is not a random IV, it has structure. Analyse it properly:
maybe it is (session_id, counter) and the low bytes increment."""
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


vals = []
for u in udp:
    r = split(u["data"])
    if not r:
        continue
    pl = r[1]
    # layout guess: [0x96][3B idx][?][8B?]
    vals.append((u["ts"], u["sp"], u["dp"], pl))

# look at byte positions inside the payload for constancy across packets
N = 48
pos_const = {}
for i in range(N):
    s = Counter(p[i] for _, _, _, p in vals if len(p) > i)
    pos_const[i] = len(s)
print("[*] distinct values per payload byte position (low = more structured):")
print("    " + " ".join(f"{i}:{c}" for i, c in pos_const.items() if i < 24))

# The first bytes: 0x96 fixed; then 3 bytes index; then a shared suffix
print("\n[*] payload[0:12] for the first packet of each flow:")
seen = set()
for ts, sp, dp, p in sorted(vals):
    key = (sp, dp)
    if key in seen:
        continue
    seen.add(key)
    print(f"   {sp}->{dp}: {p[:12].hex()}")

# check: is payload[4:12] constant per flow?
byflow = defaultdict(list)
for ts, sp, dp, p in vals:
    byflow[(sp, dp)].append(p)
print("\n[*] per-flow constant byte positions:")
for k, ps in sorted(byflow.items()):
    consts = []
    for i in range(min(len(p) for p in ps)):
        if len(set(p[i] for p in ps)) == 1:
            consts.append(i)
    print(f"   {k}: {consts[:20]}")

# Look at the 3-byte index field across ALL packets: distribution
idx = Counter(p[1:4].hex() for _, _, _, p in vals)
print(f"\n[*] bytes[1:4] distinct = {len(idx)} (of {len(vals)})")
print("    sample:", list(idx.items())[:8])

# Is bytes[1:4] = (flow_id, counter_hi, counter_lo)?
print("\n[*] bytes[1] vs flow:")
b1 = defaultdict(Counter)
for ts, sp, dp, p in vals:
    b1[(sp, dp)][p[1]] += 1
for k, c in sorted(b1.items()):
    print(f"   {k}: {sorted(c.items())[:8]}")
