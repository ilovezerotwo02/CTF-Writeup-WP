#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-decode regions C (morse) and D (DTMF) independently."""
import struct, wave
from pathlib import Path
import numpy as np

WAV = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav")


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        nch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    v = np.frombuffer(raw, dtype="<i2").astype(np.float64)
    if nch > 1:
        v = v.reshape(-1, nch)[:, 0]
    return v, sr


MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
}


def envelope(seg, sr, lo=600.0, hi=800.0):
    """Band-limited envelope via FFT mask."""
    n = len(seg)
    S = np.fft.rfft(seg)
    f = np.fft.rfftfreq(n, 1 / sr)
    S[(f < lo) | (f > hi)] = 0
    return np.abs(np.fft.irfft(S, n))


def onoff_from_env(env, frac=0.35):
    env = np.convolve(env, np.ones(32) / 32, mode="same")
    env = env / env.max()
    return env > frac, env


def main():
    x, sr = read_wav(WAV)
    x = x - x.mean()

    # ---------- region C ----------
    C0, C1 = 144001, 203920
    segC = x[C0:C1 + 1]
    env = envelope(segC, sr, 600, 820)
    on, envn = onoff_from_env(env)
    runs = []
    i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            runs.append((i, j, True))
            i = j
        else:
            j = i
            while j < len(on) and not on[j]:
                j += 1
            runs.append((i, j, False))
            i = j
    runs = [r for r in runs if (r[1] - r[0]) > 20]
    print(f"[C] {len(runs)} runs")
    marks = [(a, b) for a, b, v in runs if v]
    offs = [(a, b) for a, b, v in runs if not v]
    print(f"[C] {len(marks)} marks, {len(offs)} gaps")
    if marks:
        dots = min(b - a for a, b in marks)
        print(f"[C] unit (min mark) = {dots/sr*1000:.2f} ms")
        print("[C] mark durations ms:", " ".join(f"{(b-a)/sr*1000:.1f}" for a, b in marks[:60]))
        print("[C] gap durations ms :", " ".join(f"{(b-a)/sr*1000:.1f}" for a, b in offs[:60]))

        # classify
        unit = dots
        sym = ""
        out = ""
        prev_end = None
        for a, b, v in runs:
            if v:
                n = max(1, round((b - a) / unit))
                sym += "." if n == 1 else "-"
            else:
                gap = b - a
                if prev_end is not None and sym:
                    if gap > 5 * unit:
                        out += MORSE.get(sym, "?") + " "
                        sym = ""
                    elif gap > 2 * unit:
                        out += MORSE.get(sym, "?")
                        sym = ""
            prev_end = b
        if sym:
            out += MORSE.get(sym, "?")
        print(f"[C] DECODED: {out!r}")

    # ---------- region D ----------
    D0, D1 = 224001, 238880
    segD = x[D0:D1 + 1]
    n = len(segD)
    N = 2048
    DTMF = {
        "1": (697, 1209), "2": (697, 1336), "3": (697, 1477), "A": (697, 1633),
        "4": (770, 1209), "5": (770, 1336), "6": (770, 1477), "B": (770, 1633),
        "7": (852, 1209), "8": (852, 1336), "9": (852, 1477), "C": (852, 1633),
        "*": (941, 1209), "0": (941, 1336), "#": (941, 1477), "D": (941, 1633),
    }
    print(f"\n[D] region {n} samples = {n/sr*1000:.1f} ms")
    # frame-wise detection
    NF, H = 400, 100
    seq = []
    for i in range(0, n - NF, H):
        buf = segD[i:i + NF]
        if np.abs(buf).max() < 50:
            seq.append(None)
            continue
        s = np.abs(np.fft.rfft(buf * np.hanning(NF), 4096))
        f = np.fft.rfftfreq(4096, 1 / sr)
        best, bv = None, 0
        for ch, (fl, fh) in DTMF.items():
            il = np.argmin(np.abs(f - fl))
            ih = np.argmin(np.abs(f - fh))
            v = min(s[il - 1:il + 2].max(), s[ih - 1:ih + 2].max())
            if v > bv:
                bv, best = v, ch
        seq.append(best if bv > 0.2 * s.max() else None)

    out = ""
    last = object()
    for v in seq:
        if v != last:
            if v is not None:
                out += v
            last = v
    print(f"[D] DECODED: {out}")


if __name__ == "__main__":
    main()
