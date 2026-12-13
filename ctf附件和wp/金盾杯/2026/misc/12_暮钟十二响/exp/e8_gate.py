#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural analysis of gate.dat (11251 bytes, magic 'RQEM')."""
from pathlib import Path
import numpy as np
import collections

GATE = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\gate.dat")


def main():
    b = GATE.read_bytes()
    print(f"[*] {len(b)} bytes")
    print(f"[*] magic {b[:4]!r},  next 4 = {b[4:8].hex()}")
    print(f"[*] head: {b[:32].hex()}")
    print(f"[*] tail: {b[-32:].hex()}")

    body = b[4:]
    print(f"\n[*] body {len(body)} bytes")
    print(f"[*] 11247 = 3*3749 = {11247/3}   factor check: ", end="")
    for d in (3, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        if 11247 % d == 0:
            print(f"{d}*{11247//d}", end=" ")
    print()

    # byte histogram / entropy
    c = collections.Counter(body)
    ent = -sum((v / len(body)) * np.log2(v / len(body)) for v in c.values())
    print(f"[*] distinct={len(c)}  entropy={ent:.4f} bits/byte (max 8)")

    # chi-square vs uniform
    exp = len(body) / 256
    chi = sum((c.get(i, 0) - exp) ** 2 / exp for i in range(256))
    print(f"[*] chi2={chi:.1f} (df=255, expect ~255, 99% < 310)")

    # modulo-class bias: if encrypted with a small-period keystream, some classes
    # would be flat but the *differences* structured
    print("\n[*] per-position-mod checks:")
    for m in (3, 4, 6, 8, 12, 15, 30, 90, 125, 250):
        if len(body) % m:
            continue
        sub = [body[i::m] for i in range(m)]
        ents = []
        for s in sub:
            cc = collections.Counter(s)
            e = -sum((v / len(s)) * np.log2(v / len(s)) for v in cc.values())
            ents.append(e)
        print(f"    m={m:4d}: mean entropy {np.mean(ents):.4f}  (all flat = {np.std(ents):.4f})")

    # look for structure in the first bytes with different strides
    print("\n[*] first 64 bytes as 8 rows of 8:")
    for r in range(8):
        print("   " + " ".join(f"{v:02x}" for v in body[r * 8:(r + 1) * 8]))

    # Is it possibly a bit-packed image / text under a repeating XOR of period p?
    # Test: XOR with the first byte, look for ASCII
    print("\n[*] XOR-by-first-byte preview:")
    k = body[0]
    prev = bytes(v ^ k for v in body[:96])
    print(f"    key={k:02x} -> {prev}")

    # autocorrelation of bytes (detect repeating period)
    arr = np.frombuffer(body, dtype=np.uint8).astype(np.float64)
    arr -= arr.mean()
    ac = np.correlate(arr[:4096], arr[:4096], mode="full")[4095:]
    ac /= ac[0]
    peaks = sorted(((ac[p], p) for p in range(2, 600)), reverse=True)[:12]
    print("\n[*] top byte-autocorrelation lags (first 4096 bytes):")
    for v, p in peaks:
        print(f"    lag={p:4d}  r={v:.4f}")


if __name__ == "__main__":
    main()
