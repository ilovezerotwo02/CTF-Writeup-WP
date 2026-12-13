#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hunt for key material / config in the pcap: all printable strings, all
base64/hex-looking blobs, XOR-pattern scans on the UDP channel."""
import json, re, struct
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
PCAP = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\incident.pcapng")

# ---------- 1) printable strings over the whole file
data = PCAP.read_bytes()
print(f"[*] pcap {len(data)} bytes")
pat = re.compile(rb"[\x20-\x7e]{5,}")
seen = set()
hits = []
for m in pat.finditer(data):
    s = m.group()
    if s in seen:
        continue
    seen.add(s)
    hits.append((m.start(), s))
print(f"[*] {len(hits)} distinct printable runs >=5")
interesting = [h for h in hits if re.search(rb"[A-Za-z]{3,}", h[1])]
print(f"[*] {len(interesting)} with >=3 consecutive letters")
for off, s in interesting[:80]:
    print(f"   {off:#08x} {s!r}")

# ---------- 2) base64-like blobs
print("\n[*] base64-looking runs >=24 chars:")
for off, s in hits:
    if re.fullmatch(rb"[A-Za-z0-9+/=]{24,}", s):
        print(f"   {off:#08x} {s[:80]!r}")

# ---------- 3) hex-looking runs
print("\n[*] hex-looking runs >=32 chars:")
for off, s in hits:
    if re.fullmatch(rb"[0-9a-fA-F]{32,}", s):
        print(f"   {off:#08x} {s[:80]!r}")
