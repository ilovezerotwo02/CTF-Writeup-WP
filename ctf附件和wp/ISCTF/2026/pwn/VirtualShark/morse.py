#!/usr/bin/env python3
"""morse.py -- envelope OOK / Morse hunt across bands, thresholds and speeds.

Never tested.  If the payload was keyed onto the amplitude envelope (classic CTF
audio trick) it would show as a clean binary on/off with run lengths quantised to
dot units.  We therefore:
  1. build band envelopes (several bands) with a matched smoothing,
  2. sweep a threshold set and extract run lengths,
  3. measure how well run lengths quantise to a dot unit (this is the decisive test
     -- real Morse has runs within a few percent of {1,3,7} units, noise does not),
  4. auto-estimate WPM, decode to text, and scan for magic.
"""
import wave
import numpy as np

MAGICS = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
          b"\x1f\x8b\x08", b"%PDF", b"GIF89a", b"\x7fELF"]

w = wave.open("out2.wav", "rb")
n = w.getnframes()
raw = w.readframes(n)
w.close()
a = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.float64)
SR = 48000
S = (a[:, 0] + a[:, 1]) / 2.0
D = (a[:, 0] - a[:, 1]) / 2.0
L = a[:, 0]
R = a[:, 1]
print("N=%d  dur=%.2fs" % (len(S), len(S) / SR))

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1", "..---": "2",
    "...--": "3", "....-": "4", ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9",
}


def bandpass(x, lo, hi, sr=SR):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / sr)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def envelope(x, sr=SR, win_ms=10):
    """matched-ish envelope: rectify + box average over win_ms"""
    k = max(1, int(sr * win_ms / 1000))
    return np.convolve(np.abs(x), np.ones(k) / k, mode="same")


def runs_from_bits(b):
    """return list of (value, length) runs"""
    out = []
    cur = b[0]
    ln = 1
    for v in b[1:]:
        if v == cur:
            ln += 1
        else:
            out.append((int(cur), ln))
            cur = v
            ln = 1
    out.append((int(cur), ln))
    return out


def quantisation_score(runs, expect=(1, 3, 7), tol=0.25):
    """Fraction of runs whose length is within tol of a multiple of the dot unit,
    after fitting the dot unit.  Real Morse >> 0.9, noise ~ 2*tol = 0.5 at best."""
    lens = np.array([l for _, l in runs if l > 0], dtype=float)
    if len(lens) < 20:
        return 0.0, 0.0
    # dot unit = median of the smallest cluster
    best = (0.0, 0.0)
    for unit in np.percentile(lens, [5, 10, 15, 20, 25, 30]):
        if unit <= 0:
            continue
        r = lens / unit
        # how close to the nearest of {1,2,3,5,7} integers
        near = np.abs(r - np.round(r))
        score = (near < tol).mean()
        if score > best[0]:
            best = (score, unit)
    return best


def decode_runs(runs, unit, tol=0.35):
    """Map runs to Morse: on-runs -> dots/dashes, off-runs -> intra/letter/word."""
    text = []
    cur = ""
    for val, ln in runs:
        u = ln / unit
        if val == 1:
            cur += "." if u < 2 else "-"
        else:
            if u >= 6:
                if cur:
                    text.append(MORSE.get(cur, "?"))
                    cur = ""
                text.append(" ")
            elif u >= 2:
                if cur:
                    text.append(MORSE.get(cur, "?"))
                    cur = ""
    if cur:
        text.append(MORSE.get(cur, "?"))
    return "".join(text)


BANDS = [(80, 400), (200, 1000), (400, 2000), (300, 3400),
         (1000, 4000), (2000, 8000), (4000, 12000), (8100, 16000),
         (200, 16000), (20, 200)]
VIEWS = (("L", L), ("R", R), ("S", S), ("D", D))

print("\n%-8s %-12s %-6s %-7s %-8s %-6s %s" %
      ("view", "band", "win", "thr%", "quant", "unit", "best-printable"))
hits = []
for vn, sig in VIEWS:
    for lo, hi in BANDS:
        if hi > SR // 2:
            continue
        b = bandpass(sig, lo, hi)
        for win in (5, 10, 20, 50):
            env = envelope(b, win_ms=win)
            dec = max(1, int(SR * win / 1000))
            e = env[::dec]
            pcts = [60, 70, 75, 80, 85, 90, 95, 97, 99]
            for p in pcts:
                thr = np.percentile(e, p)
                bits = (e > thr).astype(np.uint8)
                if bits.min() == bits.max():
                    continue
                rr = runs_from_bits(bits)
                sc, unit = quantisation_score(rr)
                if sc < 0.80 or unit < 2:
                    continue
                txt = decode_runs(rr, unit)
                # printable / magic
                bs = txt.encode("ascii", "ignore")
                pr = sum(32 <= c < 127 for c in bs) / max(1, len(bs))
                for m in MAGICS:
                    if m in bs:
                        hits.append((vn, lo, hi, win, p, sc, unit, m, bs[:80]))
                if pr > 0.85 and len(txt) > 12:
                    hits.append((vn, lo, hi, win, p, sc, unit, "PRINT", txt[:80]))
                    print("%-8s %-12s %-6d %-7d %-8.3f %-6.2f %r" %
                          (vn, "%d-%d" % (lo, hi), win, p, sc, unit, txt[:60]))

print("\n=== MORSE HITS: %d ===" % len(hits))
for h in hits[:40]:
    print("  ", h)

# ---- control: same statistic on a pure noise envelope, to calibrate ----
rng = np.random.RandomState(0)
noise = rng.randn(len(S))
b = bandpass(noise, 300, 3400)
env = envelope(b, win_ms=10)[::480]
scores = []
for p in (60, 70, 75, 80, 85, 90, 95):
    bits = (env > np.percentile(env, p)).astype(np.uint8)
    sc, unit = quantisation_score(runs_from_bits(bits))
    scores.append(sc)
print("\nNULL CONTROL (white noise, same pipeline): quant scores %s"
      % ["%.3f" % s for s in scores])
print("=> any real Morse must score clearly above this control.")
