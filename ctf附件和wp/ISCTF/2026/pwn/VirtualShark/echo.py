#!/usr/bin/env python3
"""echo.py -- ECHO HIDING via cepstral analysis.  This is the one stego family
whose signature we already SEE but never decoded.

Earlier cepstrum run reported, for S: top quefrencies 21 / 96 / 48 / 24 / 27 / 33
/ 30 samples.  At 48 kHz those are 0.44 / 2.0 / 1.0 / 0.5 / 0.56 / 0.69 / 0.63
ms -- EXACTLY the delay range used by cepstral echo hiding (typical 0.5-3 ms).
We dismissed it as "only 1ms/2ms harmonic peaks, no 100 ms echo" -- but echo
hiding does NOT produce a 100 ms peak.  Two discrete, related quefrency peaks
(48 and 96 = 1:2) is the textbook signature of a TWO-ECHO binary scheme:
bit0 -> echo at d0, bit1 -> echo at d1, one bit per segment.

Decode: per segment, compute the real cepstrum, compare the peak height at d0
against d1 -> 1 bit.  Then pack bits and hunt magics.
"""
import wave, itertools
import numpy as np

SR = 48000

with wave.open("out2.wav", "rb") as w:
    n = w.getnframes()
    raw = w.readframes(n)
a = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.float64)
L = a[:, 0]
R = a[:, 1]
S = (L + R) / 2.0
D = (L - R) / 2.0
X = L * R / 32768.0
VIEWS = [("L", L), ("R", R), ("S", S), ("D", D), ("X", X)]

MAXBITS = 40000

MAGICS = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
          b"GIF89a", b"%PDF", b"\x1f\x8b\x08", b"7z\xbc\xaf", b"Rar!", b"\x7fELF",
          b"BZh9", b"RIFF", b"{\"", b"http", b"ID3"]


def pack(bits, msb=True, inv=False):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            b = bits[i + j]
            if inv:
                b ^= 1
            if msb:
                v = (v << 1) | b
            else:
                v |= b << j
        out.append(v)
    return bytes(out)


def scan(name, raw, verbose=False):
    hits = []
    for m in MAGICS:
        i = raw.find(m)
        if i >= 0:
            hits.append((m.decode("latin1"), i))
    pr = sum(1 for c in raw if 32 <= c < 127) / max(len(raw), 1)
    if hits:
        print("  *** %-46s len=%-6d printable=%.3f HITS=%s" % (name, len(raw), pr, hits))
        for m, i in hits[:2]:
            print("        ctx: %r" % raw[max(0, i - 8):i + 48])
    elif pr > 0.72:
        print("  ??? %-46s len=%-6d printable=%.3f (high printable, no magic)" %
              (name, len(raw), pr))
        print("        ctx: %r" % raw[:64])
    return bool(hits)


PAIRS = []
for d in (12, 16, 20, 21, 24, 27, 30, 32, 33, 36, 40, 44, 48, 56, 64):
    PAIRS.append((d, 2 * d))
PAIRS += [(21, 33), (24, 30), (33, 48), (48, 72), (21, 48), (24, 48), (30, 48),
          (48, 144), (96, 192), (48, 96), (96, 144)]
PAIRS = sorted(set(PAIRS))

FRAMES = [512, 1024, 2048, 4096, 8000, 8192, 16384]
total = 0
found = 0

print("=" * 78)
print("cepstral echo-hiding decode sweep")
print("=" * 78)
print("pairs=%d frames=%d views=%d" % (len(PAIRS), len(FRAMES), len(VIEWS)))

for vname, sig in VIEWS:
    for F in FRAMES:
        nb = min(len(sig) // F, MAXBITS)
        if nb < 64:
            continue
        seg = sig[:nb * F].reshape(nb, F)
        win = np.hanning(F)
        SPEC = np.fft.rfft(seg * win, axis=1)
        LOGM = np.log(np.abs(SPEC) + 1e-9)
        CEP = np.fft.irfft(LOGM, n=F, axis=1)     # real cepstrum, shape (nb, F)
        for (d0, d1) in PAIRS:
            if d1 >= F // 2:
                continue
            # robust peak: max |cep| within +-1 around the quefrency
            def peak(dd):
                lo = max(0, dd - 1)
                hi = min(F - 1, dd + 1) + 1
                return CEP[:, lo:hi].max(axis=1)
            p0, p1 = peak(d0), peak(d1)
            bits = (p1 > p0).astype(np.uint8)
            for msb in (True, False):
                for inv in (False, True):
                    raw = pack(bits, msb, inv)
                    total += 1
                    if scan("%s F=%d d=%d/%d msb=%d inv=%d" % (vname, F, d0, d1, msb, inv), raw):
                        found += 1
    print("  .. view %s done (%d streams so far, %d found)" % (vname, total, found), flush=True)

print("\nTOTAL streams=%d  FOUND=%d" % (total, found))
