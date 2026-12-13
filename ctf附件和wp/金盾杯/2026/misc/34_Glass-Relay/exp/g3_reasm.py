#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reassemble the custom UDP protocol streams and look for structure/plaintext."""
import json, re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
udp = json.loads((HERE / "udp.json").read_text(encoding="utf-8"))
for u in udp:
    u["data"] = bytes.fromhex(u["hex"])

def port_of(u):
    return u["sp"] if u["sp"] != 443 else u["dp"]

# header: [0]=len?, [1:3]=port id, [3:7]=magic b4 22 33 42, [7:17]=seq (10 bytes)
def split_header(d):
    if len(d) < 17:
        return None
    return {
        "b0": d[0],
        "portid": d[1:3].hex(),
        "magic": d[3:7].hex(),
        "seq": d[7:17].hex(),
        "payload": d[17:],
    }

flows = defaultdict(list)
for u in udp:
    flows[(port_of(u), u["sp"] == 443)].append(u)

print("[*] per flow: count, payload total, magic set")
for k in sorted(flows):
    fl = sorted(flows[k], key=lambda x: x["ts"])
    hs = [split_header(u["data"]) for u in fl]
    hs = [h for h in hs if h]
    magics = set(h["magic"] for h in hs)
    ports = set(h["portid"] for h in hs)
    total = sum(len(h["payload"]) for h in hs)
    print(f"  port={k[0]} from_server={k[1]} n={len(fl)} payload_bytes={total} "
          f"magics={magics} portids={ports}")

# Examine seq numbering: is it a counter?
print("\n[*] sequence field behaviour (port 4434, server->client):")
fl = sorted(flows[(4434, True)], key=lambda x: x["ts"])
for u in fl[:15]:
    h = split_header(u["data"])
    print(f"  seq={h['seq']} len={len(u['data'])} payload={h['payload'][:16].hex()}")

# Look for ASCII runs anywhere in all payloads
print("\n[*] scanning all payloads for printable ASCII runs >= 6:")
pat = re.compile(rb"[ -~]{6,}")
found = 0
for u in udp:
    h = split_header(u["data"])
    if not h:
        continue
    for m in pat.finditer(h["payload"]):
        s = m.group()
        print(f"    {u['src']}:{u['sp']}->{u['dp']}  {s!r}")
        found += 1
        if found > 40:
            break
    if found > 40:
        break
if not found:
    print("    (none)")
