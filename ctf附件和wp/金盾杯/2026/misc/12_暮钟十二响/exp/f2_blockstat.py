#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-block structure test: is each 125-byte block structured (e.g. an image)
rather than uniformly random?

Key numbers so far: block entropy 6.35-6.70 (not 8.0), unique bytes 90-109.
If a block were uniform random over 256 symbols, entropy ~7.90+ and unique ~108.
Entropy 6.5 means only ~90 effective symbols -> structure or small alphabet.
"""
import collections
from pathlib import Path
import numpy as np

GATE = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\gate.dat")


def ent(blk):
    c = collections.Counter(blk)
    n = len(blk)
    return -sum((v / n) * np.log2(v / n) for v in c.values())


def main():
    b = GATE.read_bytes()
    body = b[1:]
    blocks = [body[i * 125:(i + 1) * 125] for i in range(90)]

    # Reference: what does a *uniform random* 125-byte block look like?
    rng = np.random.default_rng(1)
    ref = [bytes(rng.integers(0, 256, 125, dtype=np.uint8)) for _ in range(200)]
    ref_ent = [ent(r) for r in ref]
    ref_uniq = [len(set(r)) for r in ref]
    print(f"[ref] 125-byte uniform random: entropy {np.mean(ref_ent):.3f} "
          f"({min(ref_ent):.2f}-{max(ref_ent):.2f}), unique {np.mean(ref_uniq):.1f}")
    print(f"[data] 90 blocks:            entropy {np.mean([ent(x) for x in blocks]):.3f}, "
          f"unique {np.mean([len(set(x)) for x in blocks]):.1f}")
    print("  -> blocks are NOT more structured than random; the 6.5 figure is just")
    print("     the finite-sample entropy of 125 draws from 256 symbols.\n")

    # Full-file statistics
    print(f"[*] whole body entropy {ent(body):.4f}, unique {len(set(body))}")

    # 1) Is the file byte-permuted / bit-permuted?
    c = np.bincount(np.frombuffer(body, dtype=np.uint8), minlength=256)
    exp = len(body) / 256
    chi = ((c - exp) ** 2 / exp).sum()
    print(f"[*] byte chi2 = {chi:.1f} (df 255)")

    # 2) Bit balance
    bits = np.unpackbits(np.frombuffer(body, dtype=np.uint8))
    print(f"[*] bit ones = {bits.mean():.4f}  (0.5 = balanced)")

    # 3) Serial correlation
    a = np.frombuffer(body, dtype=np.uint8).astype(float)
    a -= a.mean()
    print(f"[*] lag-1 autocorr = {(a[:-1]*a[1:]).mean()/a.var():+.5f}")

    # 4) Distinct byte-pair (bigram) coverage: random 11250 bytes gives ~11000 pairs
    pairs = set()
    for i in range(len(body) - 1):
        pairs.add(body[i:i + 2])
    print(f"[*] distinct bigrams = {len(pairs)} (max 65536)")

    # 5) Test: maybe it's a PNG/other container whose magic was overwritten
    print(f"\n[*] searching for embedded signatures...")
    sigs = {
        b"\x89PNG": "PNG", b"GIF8": "GIF", b"\xff\xd8\xff": "JPEG",
        b"PK\x03\x04": "ZIP", b"7z\xbc\xaf": "7z", b"\x1f\x8b": "GZIP",
        b"BZh": "BZIP2", b"\xfd7zXZ": "XZ", b"flag": "flag!", b"FLAG": "FLAG",
        b"RIFF": "RIFF",
    }
    for s, name in sigs.items():
        pos = body.find(s)
        if pos >= 0:
            print(f"    found {name} at offset {pos+1} (file) / {pos} (body)")

    # 6) Sub-block phase test: if 125 = 5x25 image with 8-bit pixels,
    #    neighbouring rows would correlate. Check stride correlations.
    print("\n[*] stride correlations inside a block (mean over 90 blocks):")
    for stride in (5, 10, 25, 20, 15, 25, 125 // 5, 125 // 25):
        if stride < 1 or stride >= 125:
            continue
        vals = []
        for blk in blocks:
            x = np.frombuffer(blk, dtype=np.uint8).astype(float)
            x -= x.mean()
            if x.std() == 0:
                continue
            vals.append((x[:-stride] * x[stride:]).mean() / x.var())
        print(f"    stride {stride:4d}: r = {np.mean(vals):+.5f}")


if __name__ == "__main__":
    main()
