#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify gate.dat layout and sweep cheap keystream hypotheses."""
import hashlib, json, struct, wave
from pathlib import Path
import numpy as np

BASE = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响")
GATE = BASE / "work" / "暮钟十二" / "暮钟十二" / "gate.dat"
WAV = BASE / "work" / "暮钟十二" / "暮钟十二" / "ceremony.wav"


def sha256ctr(key: bytes, data: bytes, style="be8") -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < len(data):
        if style == "be8":
            c = ctr.to_bytes(8, "big")
        elif style == "le8":
            c = ctr.to_bytes(8, "little")
        elif style == "be4":
            c = ctr.to_bytes(4, "big")
        else:
            c = str(ctr).encode()
        out += hashlib.sha256(key + c).digest()
        ctr += 1
    return bytes(a ^ b for a, b in zip(data, out))


def score(pt: bytes) -> float:
    """Fraction of printable ascii."""
    if not pt:
        return 0.0
    return sum(1 for b in pt if 32 <= b < 127 or b in (9, 10, 13)) / len(pt)


def main():
    b = GATE.read_bytes()
    print(f"[*] gate.dat {len(b)} bytes")
    print(f"[*] 1 + 90*125 = {1 + 90*125}")
    print(f"[*] header b[0] = {b[0]:#04x}")
    body = b[1:]
    print(f"[*] body = {len(body)} bytes = {len(body)/125} blocks of 125")

    # per-block entropy
    ent = []
    for i in range(90):
        blk = body[i * 125:(i + 1) * 125]
        c = np.bincount(np.frombuffer(blk, dtype=np.uint8), minlength=256)
        p = c[c > 0] / len(blk)
        ent.append(-(p * np.log2(p)).sum())
    ent = np.array(ent)
    print(f"[*] per-block entropy: min={ent.min():.3f} max={ent.max():.3f} mean={ent.mean():.3f}")

    # unique byte counts per block
    uniq = [len(set(body[i*125:(i+1)*125])) for i in range(90)]
    print(f"[*] unique bytes per block: min={min(uniq)} max={max(uniq)} mean={np.mean(uniq):.1f}")

    # ---- candidate keys
    keys = {}
    strings = ["TOLL98CC", "407290085546", "TOLL98CC407290085546",
               "407290085546TOLL98CC", "RQEM", "TOLL", "98CC",
               "TOLL 98CC", "toll98cc"]
    for s in strings:
        keys[f"raw:{s}"] = s.encode()
        keys[f"sha256:{s}"] = hashlib.sha256(s.encode()).digest()
        keys[f"md5:{s}"] = hashlib.md5(s.encode()).digest()

    # A region semitone freqs x100 as ints
    freqs = [97.7 + 4.9 * i for i in range(12)]
    for fmt in ("{:.0f}", "{:.1f}", "{:.2f}"):
        s = "".join(fmt.format(f) for f in freqs)
        keys[f"A:{s[:20]}"] = s.encode()
        keys[f"Asha:{s[:20]}"] = hashlib.sha256(s.encode()).digest()
    keys["A_ints"] = "".join(str(int(round(f * 100))) for f in freqs).encode()
    keys["A_ints_sha"] = hashlib.sha256(keys["A_ints"]).digest()

    print(f"\n[*] testing {len(keys)} candidate keys x 4 counter styles x 2 offsets")
    hits = []
    for name, k in keys.items():
        for style in ("be8", "le8", "be4", "dec"):
            for off, data in (("body", body), ("full", b), ("skip4", b[4:])):
                pt = sha256ctr(k, data, style)
                sc = score(pt)
                if sc > 0.80:
                    hits.append((sc, name, style, off, pt[:60]))
                if b"flag" in pt or b"FLAG" in pt:
                    hits.append((9.9, name, style, off, pt[:60]))
    hits.sort(reverse=True)
    if hits:
        for h in hits[:20]:
            print(f"  HIT {h[0]:.3f} {h[1]} {h[2]} {h[3]} -> {h[4]!r}")
    else:
        best = 0
        print("  no strong hit")

    # ---- also try AES-CTR / ChaCha20 with sha256 keys
    try:
        from Crypto.Cipher import AES, ChaCha20
        print("\n[*] testing AES-CTR / ChaCha20 with sha256 keys")
        for name in list(keys)[:0]:
            pass
        cnt = 0
        for name, k in keys.items():
            for kk in (hashlib.sha256(k).digest(), (k * (32 // max(1, len(k)) + 1))[:32]):
                for data, off in ((body, "body"), (b, "full")):
                    if len(kk) == 32:
                        try:
                            pt = AES.new(kk, AES.MODE_CTR,
                                         nonce=b"", initial_value=0).decrypt(data)
                            sc = score(pt)
                            cnt += 1
                            if sc > 0.80 or b"flag" in pt:
                                print(f"  AESHIT {sc:.3f} {name} {off} {pt[:60]!r}")
                            pt2 = ChaCha20.new(key=kk, nonce=b"\x00" * 8).decrypt(data)
                            sc2 = score(pt2)
                            if sc2 > 0.80 or b"flag" in pt2:
                                print(f"  CHAHIT {sc2:.3f} {name} {off} {pt2[:60]!r}")
                        except Exception:
                            pass
        print(f"  tried {cnt} AES/ChaCha combos")
    except ImportError:
        print("[!] pycryptodome missing")


if __name__ == "__main__":
    main()
