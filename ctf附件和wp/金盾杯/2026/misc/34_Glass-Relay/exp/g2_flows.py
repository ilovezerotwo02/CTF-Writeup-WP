#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analyse the custom UDP protocol: header layout, sequence, payload."""
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
print(f"[*] {len(udp)} datagrams")

for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

# group by client port
flows = defaultdict(list)
for u in udp:
    port = u["sp"] if u["sp"] != 443 else u["dp"]
    flows[port].append(u)
print(f"[*] flows by client port: { {k: len(v) for k, v in flows.items()} }")

for port in sorted(flows):
    fl = sorted(flows[port], key=lambda x: x["ts"])
    lens = Counter(len(x["data"]) for x in fl)
    print(f"\n=== port {port}: {len(fl)} pkts, lengths {dict(list(lens.items())[:8])}")
    for u in fl[:6]:
        d = u["data"]
        print(f"  {u['src']}:{u['sp']}->{u['dst']}:{u['dp']} len={len(d)} "
              f"hex={d[:32].hex()}")

    # look at the first 16 bytes to find the header
    heads = Counter(u["data"][:4].hex() for u in fl)
    print(f"  first4: {dict(list(heads.items())[:6])}")
    # bytes 4..8
    b48 = Counter(u["data"][4:8].hex() for u in fl)
    print(f"  [4:8] : {dict(list(b48.items())[:6])}")
    b8_12 = Counter(u["data"][8:12].hex() for u in fl)
    print(f"  [8:12]: {dict(list(b8_12.items())[:6])}")
