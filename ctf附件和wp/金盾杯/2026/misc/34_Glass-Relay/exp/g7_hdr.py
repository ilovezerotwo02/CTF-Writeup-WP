#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 10-byte field after magic: is it a counter, an IV, or key material?

Header layout guess:  [b0=len][b1:3=fixed][b3:7=magic 47b42233][b7:17=field10]
Actually observed:    82 72 47 b4 | 22 33 42 | 96 XX YY ZZ WW VV UU TT SS
                       ^^^^^^^^ magic2   ^^ const '96' then 8 random bytes
So the header is  [0]=0x82 [1:3]=0x7247 [?]  ...

Let me instead derive the real structure by testing every offset for constancy.
"""
import json, struct
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

# per (flow, direction) find byte positions that are constant
flows = defaultdict(list)
for u in udp:
    client = u["sp"] if u["sp"] != 443 else u["dp"]
    direction = "S2C" if u["sp"] == 443 else "C2S"
    flows[(client, direction)].append(u)

for key in sorted(flows):
    fl = flows[key]
    n = min(len(x["data"]) for x in fl)
    const = []
    for i in range(min(n, 24)):
        vals = set(x["data"][i] for x in fl)
        if len(vals) == 1:
            const.append((i, vals.pop()))
    print(f"{key}: n={len(fl)} minlen={n} constant positions {const}")

print("\n[*] so the real header is: [0..2]=0x82 0x72 0x47 [3..5]=0xb4 0x22 0x33?")
print("[*] check: byte0 varies -> it is a flags/length byte")

# Look at byte 0 vs payload length
fl = flows[(4434, "S2C")]
print("\n[*] port4434 S2C: byte0 vs total len")
for u in fl[:12]:
    d = u["data"]
    print(f"   b0={d[0]:#04x} len={len(d)}  b0&0x3f={d[0]&0x3f}  len-? = {len(d)-17}")

# distribution of b0
c = Counter(u["data"][0] for k in flows for u in flows[k])
print(f"\n[*] byte0 distribution: {sorted(c.items())[:20]} ... ({len(c)} distinct)")
