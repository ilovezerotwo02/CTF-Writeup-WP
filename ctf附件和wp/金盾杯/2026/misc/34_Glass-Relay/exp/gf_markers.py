#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan the raw pcap bytes for key-log / PEM / flag markers."""
from pathlib import Path

P = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\incident.pcapng")
data = P.read_bytes()
pats = [b"CLIENT_RANDOM", b"CLIENT_HANDSHAKE_TRAFFIC_SECRET",
        b"SERVER_HANDSHAKE_TRAFFIC_SECRET", b"PRIVATE KEY", b"BEGIN ",
        b"flag{", b"HPKE", b"vault", b"glass", b"relay", b"relay-secret",
        b"ssh-", b"AKIA", b"x25519", b"X25519", b"psk", b"PSK",
        b"keylog", b"SSLKEYLOG", b"secret", b"token", b"password", b"passwd"]
for p in pats:
    c = data.count(p)
    if c:
        i = data.find(p)
        ctx = data[max(0, i - 40):i + 80]
        print(f"{p!r:36s} x{c} at {i:#08x}\n    ctx={ctx!r}")
print("done")
