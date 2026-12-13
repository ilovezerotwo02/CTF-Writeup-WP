#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent re-extraction of the B region (72063-129562) pulse train.

Reads the WAV directly, no dependency on earlier scripts.  For each 5 ms slot we
record which of the three tones (1200/1440/1680 Hz) is present, using Goertzel.
"""
import struct
import wave
from pathlib import Path

WAV = Path(r"D:\桌面\jdxab\misc\12_暮钟十二响\work\暮钟十二\暮钟十二\ceremony.wav")

TONES = (1200.0, 1440.0, 1680.0)


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        nch, sw, sr, nframes = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nframes)
        params = (nch, sw, sr, nframes)
    assert sw == 2
    if nch == 1:
        samples = list(struct.unpack("<%dh" % nframes, raw))
    else:
        allv = struct.unpack("<%dh" % (nframes * nch), raw)
        samples = [allv[i * nch] for i in range(nframes)]
    return samples, sr, params


def goertzel(buf, sr, freq):
    """Return magnitude of `freq` in buf."""
    n = len(buf)
    if n == 0:
        return 0.0
    k = int(0.5 + n * freq / sr)
    w = 2.0 * 3.141592653589793 * k / n
    cw = __import__("math").cos(w)
    coeff = 2.0 * cw
    s0 = s1 = s2 = 0.0
    for x in buf:
        s0 = x + coeff * s1 - s2
        s2 = s1
        s1 = s0
    return (s1 * s1 + s2 * s2 - coeff * s1 * s2) ** 0.5


def main():
    samples, sr, params = read_wav(WAV)
    print(f"[*] wav: {params}, {len(samples)} samples, {len(samples)/sr:.3f}s")

    # DC removal + normalisation
    mean = sum(samples) / len(samples)
    x = [v - mean for v in samples]
    peak = max(abs(v) for v in x)
    print(f"[*] DC mean={mean:.1f}, peak={peak}")

    B0, B1 = 72063, 129562
    seg = x[B0:B1 + 1]
    print(f"[*] region B length {len(seg)} samples = {len(seg)/sr*1000:.2f} ms")

    slot = int(round(0.005 * sr))          # 5 ms
    print(f"[*] slot = {slot} samples")

    rows = []
    nslots = len(seg) // slot
    for i in range(nslots):
        buf = seg[i * slot:(i + 1) * slot]
        ms = [goertzel(buf, sr, f) for f in TONES]
        rows.append(ms)

    # global scaling
    gmax = max(max(r) for r in rows)
    print(f"[*] max goertzel = {gmax:.1f}")

    # print a compact visualisation of the first 200 slots
    for i, ms in enumerate(rows[:120]):
        bits = "".join("1" if v > 0.25 * gmax else "." for v in ms)
        amp = max(ms) / gmax
        print(f"{i:4d} t={i*5:5d}ms {bits}  amp={amp:.3f}  "
              + " ".join(f"{v/gmax:.2f}" for v in ms))

    import json
    (Path(__file__).parent / "slots.json").write_text(
        json.dumps({"slot_ms": 5, "nslots": nslots,
                    "rows": [[round(v / gmax, 4) for v in r] for r in rows]}),
        encoding="utf-8")


if __name__ == "__main__":
    main()
