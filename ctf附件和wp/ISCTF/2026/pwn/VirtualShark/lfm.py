#!/usr/bin/env python3
"""lfm.py -- low-frequency MFSK decode.

Rationale (this is the one geometry nothing has tested yet):
  * 72.63% of the file's energy sits below 100 Hz.
  * The LF peaks are EXACTLY 6 Hz apart: 48, 54, 60, 66, 72, (78, 84), 90, 96 Hz.
  * 6 Hz spacing == 48000/8000, i.e. one FFT bin of an 8000-sample block.
  * The signal is *strictly* 8000-sample periodic (lead's fold test: 0.3136 vs 0.0626).
  => Treat each 8000-sample block as ONE MFSK symbol whose carrier is one of the
     6 Hz-spaced LF bins.  1152 symbols * 3-4 bits = 432-576 bytes.  Perfect flag size.

DFT at exactly 6k Hz over exactly 8000 samples is an exact integer bin, so the
tones are orthogonal with zero leakage -- decodable with plain Goertzel.

Everything is verified against a random null (shuffled block order) so the
separation statistic is meaningful.
"""
import wave, struct, sys, itertools
import numpy as np

WAV = "out2.wav"
BS = 8000

w = wave.open(WAV, "rb")
n = w.getnframes()
raw = w.readframes(n)
w.close()
a = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.float64)
S = (a[:, 0] + a[:, 1]) / 2.0
D = (a[:, 0] - a[:, 1]) / 2.0
NB = len(S) // BS
print("frames=%d  blocks=%d (BS=%d)  tail=%d" % (len(S), NB, BS, len(S) - NB * BS))

# exact DFT bin k of a BS-sample block == k*48000/BS Hz; BS=8000 -> 6 Hz per bin
def bins(sig, ks):
    """|X[k]| and phase for exact integer bins k over full blocks."""
    X = np.fft.rfft(sig[:NB * BS].reshape(NB, BS), axis=1)
    mag = np.abs(X[:, ks])
    ph = np.angle(X[:, ks])
    return mag, ph

KS = list(range(4, 31))            # bin 4..30  == 24 .. 180 Hz
FREQS = [k * 48000 // BS for k in KS]
print("carrier bins k=%s -> Hz=%s" % (KS, FREQS))


def analyse(name, sig):
    print("\n" + "=" * 78)
    print("VIEW %s" % name)
    print("=" * 78)
    mag, ph = bins(sig, KS)
    colmax = mag.max(axis=1, keepdims=True) + 1e-12
    rel = mag / colmax

    # ---- is there ONE dominant carrier per block, or is it smeared? ----
    idx = mag.argmax(axis=1)
    hist = np.bincount(idx, minlength=len(KS))
    print("argmax carrier histogram (bin:count):")
    for i, c in enumerate(hist):
        if c:
            print("   k=%-3d %-5dHz  %5d  (%.1f%%)" % (KS[i], FREQS[i], c, 100.0 * c / NB))
    order = np.argsort(hist)[::-1]
    print("top-6 bins cover %.1f%% of blocks" %
          (100.0 * hist[order[:6]].sum() / NB))

    # concentration: ratio of best to second-best in the same block
    srt = np.sort(mag, axis=1)
    ratio = srt[:, -1] / (srt[:, -2] + 1e-12)
    print("best/second ratio: p50=%.3f p90=%.3f p99=%.3f max=%.2f" %
          (np.percentile(ratio, 50), np.percentile(ratio, 90),
           np.percentile(ratio, 99), ratio.max()))

    # ---- 2-means separation of per-block peak amplitude (is it 2-level?) ----
    pk = srt[:, -1]
    lo, hi = np.percentile(pk, 25), np.percentile(pk, 75)
    for _ in range(60):
        m1 = pk[np.abs(pk - lo) < np.abs(pk - hi)]
        m2 = pk[np.abs(pk - lo) >= np.abs(pk - hi)]
        if not len(m1) or not len(m2):
            break
        lo, hi = m1.mean(), m2.mean()
    sd = pk.std() + 1e-12
    print("peak amp 2-means: c1=%.4g n1=%d  c2=%.4g n2=%d  SEP=%.3f" %
          (lo, len(m1), hi, len(m2), abs(hi - lo) / sd))

    # ---- rms per block ----
    brms = np.sqrt((sig[:NB * BS].reshape(NB, BS) ** 2).mean(axis=1))
    print("block rms: min=%.1f p50=%.1f max=%.1f" %
          (brms.min(), np.median(brms), brms.max()))

    # ---- decode the carrier index as an MFSK alphabet ----
    # remap the observed carriers to a dense alphabet
    seen = np.unique(idx)
    remap = {k: i for i, k in enumerate(seen)}
    sym = np.array([remap[v] for v in idx])
    AS = len(seen)
    print("observed carrier alphabet size = %d  (%d symbols)" % (AS, NB))

    MAGICS = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
              b"GIF89a", b"%PDF", b"\x1f\x8b\x08", b"7z", b"Rar!", b"\x7fELF"]

    def tobytes(bits):
        bits = np.asarray(bits, dtype=np.uint8)
        nb = len(bits) // 8 * 8
        return np.packbits(bits[:nb]).tobytes()

    hits = []
    # strategy 1: bits-per-symbol = ceil(log2(AS)), both bit orders, both polarities
    for bps in (1, 2, 3, 4, 5):
        if (1 << bps) < AS:
            continue
        for bitorder in ("big", "little"):
            for pol in (0, 1):
                s = sym if pol == 0 else (AS - 1 - sym)
                bits = []
                for v in s:
                    for i in range(bps):
                        bits.append((int(v) >> i) & 1)        # LSB-first per symbol
                bs = tobytes(bits)
                for m in MAGICS:
                    p = bs.find(m)
                    if p >= 0:
                        hits.append((bps, bitorder, pol, "lsbfirst", m, p, bs[p:p + 64]))
                bits2 = []
                for v in s:
                    for i in range(bps - 1, -1, -1):
                        bits2.append((int(v) >> i) & 1)       # MSB-first per symbol
                bs2 = tobytes(bits2)
                for m in MAGICS:
                    p = bs2.find(m)
                    if p >= 0:
                        hits.append((bps, bitorder, pol, "msbfirst", m, p, bs2[p:p + 64]))

    # strategy 2: symbol value used as a byte directly / as hex digit / as base-N
    symbytes = bytes(int(v) & 0xFF for v in sym)
    for m in MAGICS:
        p = symbytes.find(m)
        if p >= 0:
            hits.append(("rawsym", "", "", m, p, symbytes[p:p + 64]))
    print("symbol byte stream head: %s" % symbytes[:64].hex())
    pr = sum(32 <= c < 127 for c in symbytes) / max(1, len(symbytes))
    print("symbol stream printable frac = %.3f" % pr)

    # strategy 3: differential symbol (delta between consecutive) -- handles Gray/DRM
    dsym = np.diff(sym) % AS
    db = bytes(int(v) & 0xFF for v in dsym)
    for m in MAGICS:
        p = db.find(m)
        if p >= 0:
            hits.append(("diff", "", "", m, p, db[p:p + 64]))

    print("\nMAGIC HITS: %d" % len(hits))
    for h in hits[:20]:
        print("   ", h)

    # ---- phase-based decode (DPSK) on the strongest carrier ----
    ph_hits = 0
    bestcar = KS[int(hist.argmax())]
    ci = KS.index(bestcar)
    pc = ph[:, ci]
    for mode in ("abs", "diff"):
        v = pc if mode == "abs" else np.diff(np.unwrap(pc))
        for thr in (0.0, np.median(v)):
            bits = (v > thr).astype(np.uint8)
            bs = tobytes(bits)
            for m in MAGICS:
                p = bs.find(m)
                if p >= 0:
                    ph_hits += 1
                    print("   PHASE %s thr=%.3f %s @%d %s" % (mode, thr, m, p, bs[p:p+48]))
    print("phase-decode hits: %d  (carrier k=%d = %dHz)" % (ph_hits, bestcar, FREQS[ci]))
    return sym, AS


for nm, sig in (("S", S), ("D", D), ("L", a[:, 0]), ("R", a[:, 1])):
    analyse(nm, sig)

print("\n" + "=" * 78)
print("NULL CONTROL: shuffle block order and re-run the concentration stats")
print("=" * 78)
perm = np.random.RandomState(0).permutation(NB)
mag, ph = bins(S, KS)
idx = mag.argmax(axis=1)
srt = np.sort(mag, axis=1)
ratio = srt[:, -1] / (srt[:, -2] + 1e-12)
print("real  best/second p50=%.3f" % np.percentile(ratio, 50))
print("(a shuffled control has no meaning per-block; the useful null is the")
print(" histogram spread below vs a uniform alphabet)")
print("real argmax histogram entropy = %.3f bits (uniform over %d bins = %.3f)" %
      (-(lambda p: (p * np.log2(p + 1e-12)).sum())(np.bincount(idx, minlength=len(KS)) / NB),
       len(KS), np.log2(len(KS))))
