#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check exact periodicity of region B and locate any deviations."""
import json, math, struct, wave
from pathlib import Path

WAV = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav")
TONES = (1200.0, 1440.0, 1680.0)


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        nch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    assert sw == 2 and nch == 1
    return list(struct.unpack("<%dh" % nf, raw)), sr


def goertzel(buf, sr, freq):
    n = len(buf)
    if n == 0:
        return 0.0
    k = int(0.5 + n * freq / sr)
    w = 2.0 * math.pi * k / n
    cw = math.cos(w)
    coeff = 2.0 * cw
    s0 = s1 = s2 = 0.0
    for v in buf:
        s0 = v + coeff * s1 - s2
        s2 = s1
        s1 = s0
    r = s1 * s1 + s2 * s2 - coeff * s1 * s2
    return math.sqrt(r) if r > 0 else 0.0


def main():
    samples, sr = read_wav(WAV)
    mean = sum(samples) / len(samples)
    x = [v - mean for v in samples]
    peak = max(abs(v) for v in x)
    x = [v / peak for v in x]

    B0, B1 = 72063, 129562
    seg = x[B0:B1 + 1]
    slot = 40                                    # 5 ms at 8 kHz
    nslots = len(seg) // slot
    amp = []
    for i in range(nslots):
        buf = seg[i * slot:(i + 1) * slot]
        amp.append([goertzel(buf, sr, f) for f in TONES])
    gmax = max(max(r) for r in amp)
    amp = [[v / gmax for v in r] for r in amp]
    print(f"[*] {nslots} slots of 5 ms = {nslots*5} ms")

    # 1) find the best period by autocorrelation of the summed envelope
    env = [sum(r) for r in amp]
    best = []
    for P in range(10, 400):
        num = sum(env[i] * env[i + P] for i in range(len(env) - P))
        den = math.sqrt(sum(env[i] ** 2 for i in range(len(env) - P))
                        * sum(env[i + P] ** 2 for i in range(len(env) - P)))
        if den:
            best.append((num / den, P))
    best.sort(reverse=True)
    print("[*] top autocorrelation periods (slots):")
    for c, P in best[:10]:
        print(f"    P={P:4d} slots = {P*5:5d} ms   r={c:.4f}")

    P = best[0][1]
    print(f"\n[*] probing period P={P} ({P*5} ms)")
    # per-slot deviation from the periodic template
    devs = []
    for i in range(len(amp)):
        t = i % P
        base = amp[t]
        d = sum(abs(amp[i][j] - base[j]) for j in range(3))
        devs.append((d, i))
    devs.sort(reverse=True)
    print("[*] largest deviations from template:")
    for d, i in devs[:40]:
        print(f"    slot {i:5d} (t={i*5:6d}ms, phase {i%P:4d}) dev={d:.3f} amp={['%.2f'%v for v in amp[i]]}")

    # 2) dump the whole envelope compactly as a strip
    print("\n[*] envelope strip (one char per slot, digits = level 0-9):")
    line = ""
    for i, r in enumerate(amp):
        lvl = min(9, int(max(r) * 10))
        line += str(lvl)
        if (i + 1) % 120 == 0:
            print(f"  {i-119:5d} {line}")
            line = ""
    if line:
        print(f"  {len(amp)-len(line):5d} {line}")

    json.dump(amp, open(Path(__file__).parent / "amp_B.json", "w"))


if __name__ == "__main__":
    main()
